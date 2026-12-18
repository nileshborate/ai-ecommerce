"""Password hashing (Episode 027).

Rule number one: a plain password is NEVER stored, logged or returned.
We store only a slow, salted hash. To check a login we hash the typed
password the same way and compare: the original can never be read back.
"""
from datetime import datetime, timedelta, timezone

import jwt
import hashlib
import secrets
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

from .config import settings

# The FIRST hasher makes every NEW hash: Argon2id (memory-hard, winner of the
# Password Hashing Competition). bcrypt is listed only so that old bcrypt hashes
# (for example users imported from another system) can still log in.

password_hash = PasswordHash((Argon2Hasher(), BcryptHasher()))

def hash_password(plain: str) -> str:
    """Return a new hash. A random salt is created every time, so the same
    password gives a different hash for every user."""
    return password_hash.hash(plain)

def verify_password(plain: str, hashed: str | None) -> bool:
    """True if the password matches. A broken or unknown hash is a failed
    login, never a crash (500). No hash (Google-only account): always False."""
    if hashed is None:
        return False
    try:
        return password_hash.verify(plain, hashed)
    except UnknownHashError:
        return False

def verify_and_update(plain: str, hashed: str | None) -> tuple[bool, str | None]:
    """Check the password AND tell us if the hash is outdated.

    Returns (valid, new_hash). new_hash is not None when the stored hash uses
    an old algorithm or old settings: save it, and the user is upgraded
    silently at their next successful login.
    """
    if hashed is None:                       # Episode 035: Google-only account
        verify_password(plain, DUMMY_HASH)   # same time as a wrong password
        return False, None
    try:
        return password_hash.verify_and_update(plain, hashed)
    except UnknownHashError:
        return False, None

# A real Argon2 hash of a random value. Used when the email does not exist, so a
# wrong email takes as long as a wrong password (Episode 029, timing attacks).
DUMMY_HASH = password_hash.hash("not-a-real-user-password")

# ---------------- JWT access tokens (Episode 029) ----------------

def create_access_token(user_id: int, expires_minutes: int | None = None) -> str:
    """A signed token that says: "this is user <id>, valid until <exp>".

    The payload is only Base64 encoded, NOT encrypted: anyone can read it.
    So never put a password, email or other secret inside. The signature
    makes it impossible to CHANGE without the secret key.
    """
    now = datetime.now(timezone.utc)
    minutes = expires_minutes if expires_minutes is not None else settings.access_token_expire_minutes
    payload = {
        "sub": str(user_id),           # subject: who the token is about (must be a string)
        "type": "access",              # refresh tokens come in Episode 030
        # issued at. Episode 031: with microseconds (a float, still valid JWT), so a
        # token made in the SAME second as a password change can be told apart.
        "iat": now.timestamp(),
        "exp": now + timedelta(minutes=minutes),   # expires at
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> dict:
    """Check signature and expiry and return the payload.

    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError.
    algorithms=[...] is a whitelist: a token that says "alg": "none" is rejected.
    """
    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
        options={"require": ["exp", "iat", "sub"]},
    )
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Not an access token")
    return payload

# ---------------- Two-factor challenge token (Episode 036) ----------------

def create_challenge_token(user_id: int) -> str:
    """Proof that the PASSWORD step was passed. Not an access token:
    get_current_user rejects it ("type" is "2fa"). Lives only a few minutes."""
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "type": "2fa", "iat": now.timestamp(),"exp": now + timedelta(minutes=settings.two_factor_challenge_minutes)}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

def decode_challenge_token(token: str) -> int:
    """Return the user id. Raises jwt.InvalidTokenError (expired, changed, wrong type)."""
    payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm],options={"require": ["exp", "iat", "sub"]})
    if payload.get("type") != "2fa":
        raise jwt.InvalidTokenError("Not a two-factor challenge token")
    return int(payload["sub"])


def new_refresh_token() -> str:
    """A random, opaque refresh token: 64 characters, no data inside.
    Unlike the JWT, it means nothing without our database."""
    return secrets.token_urlsafe(48)

def hash_refresh_token(token: str) -> str:
    """SHA-256 is fine HERE (not for passwords): the token is 48 random bytes,
    so there is nothing to guess, and a fast hash lets us look it up quickly."""
    return hashlib.sha256(token.encode()).hexdigest()
