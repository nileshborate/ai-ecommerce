"""Login with Google (Episode 035).

Three cases, in this order:
1. This Google account is already linked  → log that user in.
2. Not linked, but a user with the same (Google-verified) email exists
    → link Google to that account, then log in.
3. Nobody has this email → create a new customer (no password), then log in.
"""
import logging
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..core.google import GoogleIdentity
from ..models import OAuthAccount, User
from ..repositories import oauth_account_repository as oauth_repo
from ..repositories import user_repository
from ..schemas.auth import Token, TwoFactorRequired
from . import two_factor_service

logger = logging.getLogger("shopsphere.auth")

PROVIDER = "google"

def _now() -> datetime:
    return datetime.now(timezone.utc)


def login_with_google(db: Session, identity: GoogleIdentity) -> Token | TwoFactorRequired:
    link = oauth_repo.get_by_provider_id(db, PROVIDER, identity.sub)
    if link is not None:
        user = user_repository.get(db, link.user_id)                    # case 1
    else:
        if not identity.email_verified:
            # Without Google's proof we must NOT trust the email: someone could
            # take over an existing ShopSphere account with it.
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Google has not verified this email address")
        email = identity.email.strip().lower()
        user = user_repository.get_by_email(db, email)
        if user is None:                                                 # case 3
            user = user_repository.add(db, User(
                email=email,
                full_name=(identity.name.strip() or email.split("@")[0])[:120],
                password_hash=None,                  # Google-only: no password yet
                email_verified_at=_now(),            # Google already proved the inbox
            ))
            db.flush()                               # gives user.id for the link below
            logger.info("User created with Google: id=%s", user.id)
        else:                                                            # case 2
            if not user.is_active:
                raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is disabled")
            if user.email_verified_at is None:
                user.email_verified_at = _now()      # Google's proof counts for us too
        oauth_repo.add(db, OAuthAccount(user_id=user.id, provider=PROVIDER,
                                        provider_user_id=identity.sub, email=email))
        try:
            db.commit()
        except IntegrityError:
            # Two clicks at the same moment: the UNIQUE constraints win.
            db.rollback()
            raise HTTPException(status.HTTP_409_CONFLICT, "Google account is already linked")
        logger.info("Google account linked: user_id=%s", user.id)        # never the token

    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is disabled")
    user.last_login_at = _now()
    db.commit()
    # Episode 036: Google is only the FIRST factor. An admin with 2FA still needs his code.
    return two_factor_service.tokens_or_challenge(db, user, method="google")
