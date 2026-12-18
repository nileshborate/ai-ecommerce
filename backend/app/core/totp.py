"""Two-factor login with TOTP (Episode 036).

TOTP = Time-based One-Time Password (RFC 6238). The server and the phone
share ONE secret. Both compute:   code = HMAC(secret, current 30-second window)
→ the same 6 digits, without any internet connection. The code changes every
30 seconds, so a stolen code is useless a minute later.
"""
import base64
import hashlib
import hmac
import io
import secrets
import time

import pyotp
import segno
from cryptography.fernet import Fernet, InvalidToken

from .config import settings

STEP_SECONDS = 30
BACKUP_CODE_COUNT = 10


# ---------- the shared secret, encrypted in the database ----------

def _fernet() -> Fernet:
    # Fernet needs a 32-byte key: we derive it from our setting with SHA-256.
    key = hashlib.sha256(settings.totp_encryption_key.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def new_secret() -> str:
    return pyotp.random_base32()          # 32 base32 characters = 160 random bits


def encrypt_secret(secret: str) -> str:
    return _fernet().encrypt(secret.encode()).decode()


def decrypt_secret(stored: str) -> str:
    try:
        return _fernet().decrypt(stored.encode()).decode()
    except InvalidToken as exc:          # wrong TOTP_ENCRYPTION_KEY
        raise ValueError("Cannot decrypt the TOTP secret") from exc


# ---------- QR code for the authenticator app ----------

def provisioning_uri(secret: str, email: str) -> str:
    # otpauth://totp/ShopSphere:admin@example.com?secret=...&issuer=ShopSphere
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name=settings.totp_issuer)


def qr_png(uri: str) -> bytes:
    buffer = io.BytesIO()
    segno.make(uri, error="m").save(buffer, kind="png", scale=8, border=2)
    return buffer.getvalue()


# ---------- checking a 6-digit code ----------

def current_step() -> int:
    return int(time.time()) // STEP_SECONDS


def verify_code(secret: str, code: str, last_step: int | None) -> int | None:
    """Return the 30-second window the code belongs to, or None.

    We accept the window before and after "now" too (phone clocks are a little
    off), but never a window that was already used: no replay of the same code.
    """
    totp = pyotp.TOTP(secret)
    now = current_step()
    for step in (now - 1, now, now + 1):
        if last_step is not None and step <= last_step:
            continue
        if hmac.compare_digest(totp.generate_otp(step), code):
            return step
    return None


# ---------- backup codes ----------

def new_backup_codes() -> list[str]:
    # "3f9a1-c07be": 10 hex characters = 40 random bits each
    return [f"{c[:5]}-{c[5:]}" for c in (secrets.token_hex(5) for _ in range(BACKUP_CODE_COUNT))]


def hash_backup_code(code: str) -> str:
    normalized = code.strip().lower().replace("-", "").replace(" ", "")
    return hashlib.sha256(normalized.encode()).hexdigest()


def looks_like_totp(code: str) -> bool:
    return len(code) == 6 and code.isdigit()
