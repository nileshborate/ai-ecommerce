"""Reusable FastAPI dependencies (Episode 029)."""
import logging
from datetime import timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models import Role, User
from ..repositories import user_repository
from .config import settings
from .security import decode_access_token

# Reads "Authorization: Bearer <token>" from the request.
# tokenUrl tells Swagger where the login form is: this adds the Authorize button.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_prefix}/auth/login", auto_error=False)
# Episode 036: a second way in Swagger's Authorize dialog: paste an access token.
# Needed after two-factor login, because the password form cannot ask for a code.
bearer_scheme = HTTPBearer(auto_error=False, description="Paste an access token (e.g. from /auth/2fa/verify)")

# 401 must say which auth scheme to use (HTTP standard): WWW-Authenticate: Bearer
AUTH_HEADERS = {"WWW-Authenticate": "Bearer"}

logger = logging.getLogger("shopsphere.auth")


def get_current_user(token: str | None = Depends(oauth2_scheme), bearer: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
    """Turn the token into the logged-in User, or stop the request with 401."""
    # Both read the same "Authorization: Bearer ..." header; Swagger just shows two ways to set it.
    token = token or (bearer.credentials if bearer else None)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated", headers=AUTH_HEADERS)
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired", headers=AUTH_HEADERS)
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials", headers=AUTH_HEADERS)

    user = user_repository.get(db, int(payload["sub"]))
    # The token can outlive the account: deleted or blocked users are rejected here.
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials", headers=AUTH_HEADERS)

    # Episode 031: after a password change, older access tokens stop working at once
    # (not 15 minutes later).
    if user.password_changed_at is not None:
        changed = user.password_changed_at
        changed = changed if changed.tzinfo else changed.replace(tzinfo=timezone.utc)   # SQLite is naive
        if payload["iat"] < changed.timestamp():
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Password changed, please log in again", headers=AUTH_HEADERS)
    return user

def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Only admins pass (Episode 032).

    It builds on get_current_user, so every login check runs first: no / bad / expired token -> 401 (who are you?) logged in, but not admin -> 403 (I know you, but you may not)
    The role is read from the database on every request, so a demoted
    admin is stopped at once, even with a token that is still valid.
    """
    if current_user.role != Role.ADMIN:
        logger.warning("Admin access denied: user_id=%s", current_user.id)
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")
    # Episode 036: an admin account is worth attacking, so a password alone is not enough.
    if settings.admin_2fa_required and current_user.totp_enabled_at is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Turn on two-factor login first (/auth/2fa/setup)")
    return current_user

# Episode 037: the admin himself, for the audit log. Used next to **ADMIN_ONLY,
# FastAPI runs require_admin only ONCE per request (dependencies are cached).
AdminUser = Annotated[User, Depends(require_admin)]

# Put on every write endpoint of the catalog: @router.post(..., **ADMIN_ONLY)
ADMIN_ONLY = {
    "dependencies": [Depends(require_admin)],
    "responses": {401: {"description": "Missing, invalid or expired token"}, 403: {"description": "Admin access required, or two-factor login is off"}},
}


def require_verified_email(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Logged in AND email verified (Episode 034).
    Unverified customers may log in, browse and fill a cart. Things that
    need a real, reachable email (placing an order, in a later episode)
    will use this dependency.
    """
    if current_user.email_verified_at is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Please verify your email first")
    return current_user