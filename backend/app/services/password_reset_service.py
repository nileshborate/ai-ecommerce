"""Forgot password and reset with a one-time link (Episode 033)."""
import logging
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..core import email as mailer
from ..core.config import settings
from ..core.passwords import password_problems
from ..core.security import hash_password, hash_refresh_token
from ..models import PasswordResetToken
from ..repositories import password_reset_repository as repo
from ..repositories import refresh_token_repository, user_repository

logger = logging.getLogger("shopsphere.auth")

# Same answer for every email: an attacker cannot find out who has an account.
FORGOT_MESSAGE = "If that email is registered, a reset link has been sent."
INVALID_LINK = "Invalid or expired reset link"

def _now() -> datetime:
    return datetime.now(timezone.utc)


def _aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

def request_reset(db: Session, email: str) -> None:
    """Create a reset link and email it. Silent when the email is unknown."""
    user = user_repository.get_by_email(db, email)
    if user is None or not user.is_active:
        logger.info("Password reset requested for an unknown or blocked account")
        return                                   # same answer, nothing sent
    
    now = _now()
    repo.invalidate_open_for_user(db, user.id, now)     # older links stop working
    raw = secrets.token_urlsafe(32)                      # 43 random characters, goes in the email
    repo.add(db, PasswordResetToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw),              # same SHA-256 helper as refresh tokens
        expires_at=now + timedelta(minutes=settings.password_reset_expire_minutes),
    ))
    db.commit()
    
    link = f"{settings.frontend_url}/reset-password?token={raw}"
    mailer.send_email(
        to=user.email,
        subject="Reset your ShopSphere password",
        body=(f"Hi {user.full_name},\n\nOpen this link to choose a new password:\n{link}\n\n" f"It works once and expires in {settings.password_reset_expire_minutes} minutes.\n" "If you did not ask for this, ignore this email: your password stays the same."),
    )
    logger.info("Password reset link sent: user_id=%s", user.id)   # never the token

def reset_password(db: Session, token: str, new_password: str) -> None:
    """Check the link, set the new password, log out every device."""
    now = _now()
    row = repo.get_by_hash(db, hash_refresh_token(token))
    if row is None or row.used_at is not None or _aware(row.expires_at) <= now:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_LINK)

    user = user_repository.get(db, row.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_LINK)
    problems = password_problems(new_password, email=user.email, full_name=user.full_name)
    if problems:
        raise HTTPException(422, "Password needs: " + ", ".join(problems))
    
    row.used_at = now                                    # one-time: the link is dead now
    user.password_hash = hash_password(new_password)
    user.password_changed_at = now                       # old access tokens -> 401 (EP031)
    if user.email_verified_at is None:
        user.email_verified_at = now                # Episode 034: the link proved the email too
    refresh_token_repository.revoke_all_for_user(db, user.id, now)   # every device logged out
    db.commit()
    logger.info("Password reset done, all sessions revoked: user_id=%s", user.id)