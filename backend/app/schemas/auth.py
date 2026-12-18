from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from ..core.passwords import MAX_LENGTH, password_problems


class Token(BaseModel):
    """The login answer. Field names follow the OAuth2 standard, so Swagger
    and other OAuth2 clients understand it."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int          # seconds, so the frontend knows when to refresh
    # Episode 030
    refresh_token: str
    refresh_expires_in: int  # seconds (7 days)

class RefreshRequest(BaseModel):
    """Body for /auth/refresh and /auth/logout."""

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=20, max_length=200)

class ForgotPassword(BaseModel):
    """Body for POST /auth/forgot-password (Episode 033)."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr

class ResetPassword(BaseModel):
    """Body for POST /auth/reset-password: the token from the email + a new password."""

    model_config = ConfigDict(extra="forbid")

    token: str = Field(min_length=20, max_length=200)
    new_password: str = Field(max_length=MAX_LENGTH, json_schema_extra={"format": "password"})

    @field_validator("new_password")
    @classmethod
    def strong(cls, value: str) -> str:
        problems = password_problems(value)      # email + name are checked in the service
        if problems:
            raise ValueError("Password needs: " + ", ".join(problems))
        return value

class Message(BaseModel):
    message: str

class VerifyEmail(BaseModel):
    """Body for POST /auth/verify-email: the token from the email (Episode 034)."""
    model_config = ConfigDict(extra="forbid")
    token: str = Field(min_length=20, max_length=200)

class GoogleLogin(BaseModel):
    """Body for POST /auth/google (Episode 035): the ID token that Google's
    login button gives the browser. A JWT signed by GOOGLE, not by us."""
    model_config = ConfigDict(extra="forbid")
    id_token: str = Field(min_length=20, max_length=4096)

class TwoFactorRequired(BaseModel):
    """Login answer when the password was right but a code is still needed.
    No access token yet: only a short challenge token for /2fa/verify."""
    two_factor_required: bool = True
    challenge_token: str
    expires_in: int          # seconds

class TwoFactorSetup(BaseModel):
    """Shown ONCE by /2fa/setup: scan the QR code, or type the secret by hand."""
    secret: str              # base32, for typing into the app by hand
    otpauth_uri: str         # what the QR code contains
    qr_code_url: str         # GET this URL (logged in) for the QR image

class TwoFactorCode(BaseModel):
    """A 6-digit code from the app, or a backup code like a1b2c-3d4e5."""
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=6, max_length=20)

class TwoFactorVerify(TwoFactorCode):
    challenge_token: str = Field(min_length=20, max_length=2048)

class BackupCodes(BaseModel):
    """Shown ONCE when two-factor login is turned on. We keep only hashes."""
    backup_codes: list[str]
    message: str