"""Login sessions: issue, rotate and revoke tokens (Episode 030)."""
import logging
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.deps import AUTH_HEADERS
from ..models import RefreshToken, User
from ..repositories import refresh_token_repository as repo
from ..repositories import user_repository
from ..schemas.auth import Token
from ..schemas.user import ChangePassword
from ..core.passwords import password_problems
from ..core.security import create_access_token, hash_password, hash_refresh_token, new_refresh_token, verify_password

logger = logging.getLogger("shopsphere.auth")

def _now() -> datetime:
    return datetime.now(timezone.utc)

def _aware(value: datetime) -> datetime:
    # SQLite gives naive datetimes back; PostgreSQL gives aware ones. Treat both as UTC.
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

def _unauthorized(message: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, message, headers=AUTH_HEADERS)

def issue_tokens(db: Session, user: User, family_id: str | None = None) -> Token:
    """New access token + new refresh token. family_id=None means a new login."""
    raw = new_refresh_token()
    repo.add(db, RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw),            # only the hash is stored
        family_id=family_id or uuid.uuid4().hex,
        expires_at=_now() + timedelta(days=settings.refresh_token_expire_days),
    ))
    db.commit()
    return Token(
        access_token=create_access_token(user.id),
        expires_in=settings.access_token_expire_minutes * 60,
        refresh_token=raw,                              # the raw value leaves only once
        refresh_expires_in=settings.refresh_token_expire_days * 24 * 3600,
    )
def refresh(db: Session, raw_token: str) -> Token:
    """Rotation: the old refresh token is used up, a new pair comes back."""
    stored = repo.get_by_hash(db, hash_refresh_token(raw_token))
    if stored is None:
        raise _unauthorized("Invalid refresh token")

    now = _now()
    if stored.revoked_at is not None:
        # A used or logged-out token came back: someone may have stolen it.
        # We cannot know who is the real user, so we end the whole login.
        repo.revoke_family(db, stored.family_id, now)
        db.commit()
        logger.warning("Refresh token reuse detected: user_id=%s family=%s", stored.user_id, stored.family_id)
        raise _unauthorized("Refresh token reused, please log in again")
    if _aware(stored.expires_at) <= now:
        raise _unauthorized("Refresh token expired, please log in again")

    user = user_repository.get(db, stored.user_id)
    if user is None or not user.is_active:
        raise _unauthorized("Invalid refresh token")

    stored.revoked_at = now                              # used up: one-time ticket
    return issue_tokens(db, user, family_id=stored.family_id)   # commits both changes

def logout(db: Session, raw_token: str) -> None:
    """End THIS device's session. Unknown or already revoked: nothing to do."""
    stored = repo.get_by_hash(db, hash_refresh_token(raw_token))
    if stored is not None and stored.revoked_at is None:
        stored.revoked_at = _now()
        db.commit()

def logout_all(db: Session, user: User) -> None:
    """End the sessions on ALL devices (for example after a password change)."""
    repo.revoke_all_for_user(db, user.id, _now())
    db.commit()
    logger.info("All sessions revoked: user_id=%s", user.id)
    

def change_password(db: Session, user: User, payload: ChangePassword) -> Token:
    """Change the password and end every other session (Episode 031).
    1. The CURRENT password must be right: a stolen access token alone(an unlocked laptop, a leaked token) cannot take over the account.
    2. Store the new hash and the time of the change: older access tokensnow fail in get_current_user.
    3. Revoke ALL refresh tokens: every other device must log in again.
    4. Give THIS device a fresh pair, so the user is not thrown out.
    """
    if user.password_hash is None:
        # Episode 035: a Google-only account has no password to "change".
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "This account has no password yet. Use forgot password to set one.")
    if not verify_password(payload.current_password, user.password_hash):
        # 400, not 401: the token is fine, the typed password is wrong.
        # A 401 would make the frontend think the session expired.
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    problems = password_problems(payload.new_password, email=user.email, full_name=user.full_name)
    if problems:
        raise HTTPException(422, "Password needs: " + ", ".join(problems))

    now = _now()
    user.password_hash = hash_password(payload.new_password)
    user.password_changed_at = now
    repo.revoke_all_for_user(db, user.id, now)
    db.commit()
    logger.info("Password changed, all sessions revoked: user_id=%s", user.id)
    return issue_tokens(db, user)          # a new login family for this device