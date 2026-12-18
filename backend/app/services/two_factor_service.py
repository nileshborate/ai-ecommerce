"""Two-factor login for admins (Episode 036).

Turning it on:   /2fa/setup  → secret + QR code (not active yet)
                 /2fa/enable → first code proves the app works → ON + backup codes
Logging in:      /login (or /google) → password OK → challenge token, no access token
                 /2fa/verify → challenge token + code → access + refresh token
"""
import logging
from datetime import datetime, timezone

import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..core import totp
from ..core.config import settings
from ..core.rate_limit import too_many_attempts, two_factor_limiter
from ..core.security import create_challenge_token, decode_challenge_token
from ..models import User
from ..repositories import backup_code_repository as backup_repo
from ..repositories import refresh_token_repository, user_repository
from ..schemas.auth import BackupCodes, Token, TwoFactorRequired, TwoFactorSetup
from . import audit_service, auth_service

logger = logging.getLogger("shopsphere.auth")

INVALID_CODE = "Invalid code"


def _now() -> datetime:
    return datetime.now(timezone.utc)


# ---------- turning it on ----------

def start_setup(db: Session, user: User) -> TwoFactorSetup:
    if user.totp_enabled_at is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Two-factor login is already on")
    secret = totp.new_secret()
    user.totp_secret = totp.encrypt_secret(secret)      # pending: not active until /enable
    user.totp_last_step = None
    db.commit()
    return TwoFactorSetup(secret=secret, otpauth_uri=totp.provisioning_uri(secret, user.email),
                          qr_code_url=f"{settings.api_prefix}/auth/2fa/qr")


def pending_qr(user: User) -> bytes:
    if user.totp_secret is None or user.totp_enabled_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No two-factor setup in progress")
    secret = totp.decrypt_secret(user.totp_secret)
    return totp.qr_png(totp.provisioning_uri(secret, user.email))


def enable(db: Session, user: User, code: str) -> BackupCodes:
    if user.totp_enabled_at is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Two-factor login is already on")
    if user.totp_secret is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Start with /auth/2fa/setup first")
    step = totp.verify_code(totp.decrypt_secret(user.totp_secret), code.strip(), None)
    if step is None:
        # The app and the server do not agree yet (wrong scan, phone clock off).
        raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_CODE)
    now = _now()
    user.totp_enabled_at = now
    user.totp_last_step = step
    codes = totp.new_backup_codes()
    backup_repo.replace_all(db, user.id, [totp.hash_backup_code(c) for c in codes])
    # Sessions that were opened with the password alone end now (other devices).
    refresh_token_repository.revoke_all_for_user(db, user.id, now)
    audit_service.record(db, "2fa.enabled", actor=user, entity_type="user", entity_id=user.id)   # Episode 037
    db.commit()
    logger.info("Two-factor login turned on: user_id=%s", user.id)
    return BackupCodes(backup_codes=codes,
                       message="Save these codes now. Each works once. We cannot show them again.")


# ---------- logging in ----------

def tokens_or_challenge(db: Session, user: User, method: str = "password") -> Token | TwoFactorRequired:
    """Called after the FIRST factor (password or Google) was correct."""
    if user.totp_enabled_at is None:
        audit_service.record(db, "login.succeeded", actor=user, entity_type="user", entity_id=user.id,
                             changes={"method": method})
        return auth_service.issue_tokens(db, user)          # commits the audit row too
    return TwoFactorRequired(challenge_token=create_challenge_token(user.id),
                             expires_in=settings.two_factor_challenge_minutes * 60)


def verify(db: Session, challenge_token: str, code: str) -> Token:
    try:
        user_id = decode_challenge_token(challenge_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Login took too long, please start again")
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid challenge token")
    user = user_repository.get(db, user_id)
    if user is None or not user.is_active or user.totp_enabled_at is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid challenge token")

    # Episode 037: 6 digits are only 1,000,000 codes. Without a limit, a script with
    # the password could try them all within the 5 minutes of one challenge token.
    key = f"user:{user.id}"
    wait = two_factor_limiter.retry_after(key)
    if wait:
        raise too_many_attempts(wait)

    code = code.strip()
    if totp.looks_like_totp(code):
        method = "totp"
        step = totp.verify_code(totp.decrypt_secret(user.totp_secret), code, user.totp_last_step)
        if step is None:
            _wrong_code(db, user, key, method)
        user.totp_last_step = step                       # this code cannot be used again
    else:
        method = "backup_code"
        backup = backup_repo.get_unused(db, user.id, totp.hash_backup_code(code))
        if backup is None:
            _wrong_code(db, user, key, method)
        backup_repo.mark_used(backup, _now())
        logger.info("Backup code used: user_id=%s, left=%s", user.id, backup_repo.count_unused(db, user.id) - 1)
    two_factor_limiter.reset(key)
    audit_service.record(db, "login.succeeded", actor=user, entity_type="user", entity_id=user.id,
                         changes={"method": method})         # the method, never the code
    return auth_service.issue_tokens(db, user)           # commits the changes above too


def _wrong_code(db: Session, user: User, key: str, method: str):
    two_factor_limiter.fail(key)
    audit_service.record(db, "login.code_failed", actor=user, entity_type="user", entity_id=user.id,
                         changes={"method": method})
    db.commit()
    logger.warning("Wrong two-factor code: user_id=%s method=%s", user.id, method)
    raise HTTPException(status.HTTP_400_BAD_REQUEST, INVALID_CODE)
