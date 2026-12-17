"""Verify that an email address really belongs to the customer (Episode 034)."""
import logging
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..core import email as mailer
from ..core.config import settings
from ..core.security import hash_refresh_token
from ..models import EmailVerificationToken, User
from ..repositories import email_verification_repository as repo
from ..repositories import user_repository

logger = logging.getLogger("shopsphere.auth")

INVALID_LINK = "Invalid or expired verification link"
ALREADY_VERIFIED = "Email is already verified"

def _now() -> datetime:
    return datetime.now(timezone.utc)

def _aware(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

def send_verification(db: Session, user: User) -> None:
    """Create a fresh 24-hour link and email it. Older links stop working."""
    now = _now()
    repo.invalidate_open_for_user(db, user.id, now)
    raw = secrets.token_urlsafe(32)
    repo.add(db, EmailVerificationToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw),           # only the SHA-256 hash is stored
        expires_at=now + timedelta(hours=settings.email_verify_expire_hours),
    ))
    db.commit()

    link = f"{settings.frontend_url}/verify-email?token={raw}"
    mailer.send_email(
        to=user.email,
        subject="Verify your ShopSphere email",
        body=(f"Hi {user.full_name},\n\nWelcome to ShopSphere! Please confirm your email:\n{link}\n\n"f"The link works once and expires in {settings.email_verify_expire_hours} hours."),
    )
    logger.info("Verification email sent: user_id=%s", user.id)   # never the token

def resend(db: Session, user: User) -> str:
    """"Send it again" for the logged-in user."""
    if user.email_verified_at is not None:
        return ALREADY_VERIFIED
    send_verification(db, user)
    return "Verification email sent"

def verify(db: Session, token: str) -> User:
    """Check the link and mark the email as verified."""
    now = _now()
    row = repo.get_by_hash(db, hash_refresh_token(token))
    if row is None or row.used_at is not None or _aware(row.expires_at) <= now:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_LINK)
    user = user_repository.get(db, row.user_id)
    if user is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_LINK)

    row.used_at = now                                 # one-time
    if user.email_verified_at is None:
        user.email_verified_at = now
    db.commit()
    db.refresh(user)
    logger.info("Email verified: user_id=%s", user.id)
    return user