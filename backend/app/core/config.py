from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .version import read_version

# backend/ folder: app/core/config.py -> parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or backend/.env."""

    app_name: str = "ShopSphere API"
    app_description: str = "AI Ecommerce course — backend foundation"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://shopsphere_user:change-me@localhost:5432/shopsphere"
    # Episode 024: a SEPARATE database for automated tests (name must end with "_test").
    # Empty = tests use an in-memory SQLite database instead.
    test_database_url: str = ""
    # Episode 026: every business endpoint lives under this prefix, e.g. /api/v1/products.
    api_prefix: str = "/api/v1"
    # Websites allowed to call this API from a browser (the React dev server).
    # In .env as a JSON list: CORS_ORIGINS=["http://localhost:5173"]
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    log_level: str = "INFO"
    log_format: str = "text"   # "text" or "json"
    # Episode 029: JWT login. The secret signs every token: whoever knows it can
    # create tokens for ANY user. Real value only in backend/.env, never in git.
    # Create one with:  python -c "import secrets; print(secrets.token_urlsafe(48))"
    jwt_secret_key: str = "dev-only-change-me-in-env-file-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    # Episode 030: a refresh token keeps the user logged in for a week.
    refresh_token_expire_days: int = 7
    
    # Episode 033: forgot password. The reset link points to the React page.
    frontend_url: str = "http://localhost:5173"
    password_reset_expire_minutes: int = 30
    email_verify_expire_hours: int = 24      # Episode 034: longer than a reset link
    # Episode 035: "Login with Google". The OAuth Client ID from Google Cloud Console.
    # Not a secret (it is visible in every browser), but it says WHICH app the
    # Google token must be made for. Empty = Google login switched off.
    google_client_id: str = ""
    
    # Episode 036: two-factor login (TOTP) for admins.
    admin_2fa_required: bool = True          # admins must turn it on before admin endpoints work
    totp_issuer: str = "ShopSphere"          # the name shown in the authenticator app
    # Encrypts the TOTP secrets in the database. Like the JWT secret: long, random, only in .env.
    totp_encryption_key: str = "dev-only-change-me-totp-key-0123456789"
    two_factor_challenge_minutes: int = 5    # time to type the code after the password
    
    # Episode 037: security hardening.
    max_request_body_bytes: int = 1_048_576  # 1 MB: no JSON body of ours is bigger
    login_max_failures: int = 5              # wrong passwords per email ...
    login_ip_max_failures: int = 20          # ... and per IP address (many emails, one attacker)
    login_window_minutes: int = 15           # failures older than this are forgotten
    two_factor_max_failures: int = 5         # wrong codes per user at /2fa/verify
    
    # Episode 050: review photos. Saved on the server's disk for now (S3 in Episode 178).
    media_dir: str = "backend/media"         # git-ignored folder for uploaded files
    media_url: str = "/media"                # where the browser finds them (later: the CDN address)
    review_photo_max_bytes: int = 3_145_728  # 3 MB per photo
    review_photos_per_review: int = 4
    review_photo_max_pixels: int = 40_000_000  # 40 megapixels: bigger is a "decompression bomb"
    upload_max_request_bytes: int = 4_194_304  # 4 MB: the body limit for upload endpoints only
    
    @property
    def app_version(self) -> str:
        # Episode 033: NOT a setting any more. The one source is backend/VERSION,
        # so .env, .env.example and the tests never need a version change again.
        return read_version()
    
    @model_validator(mode="after")
    def safe_secret_in_production(self) -> "Settings":
        # Fail at startup, not after a hacker found the default key.
        if self.environment == "production" and (
            self.jwt_secret_key.startswith("dev-only") or len(self.jwt_secret_key) < 32
        ):
            raise ValueError("Set a strong JWT_SECRET_KEY (32+ characters) in production")
        if self.environment == "production" and (
            self.totp_encryption_key.startswith("dev-only") or len(self.totp_encryption_key) < 32
        ):
            raise ValueError("Set a strong TOTP_ENCRYPTION_KEY (32+ characters) in production")
        return self
    
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    
    @property
    def media_path(self) -> Path:
        """Episode 050: the media folder as a FULL path, read from the repository root."""
        path = Path(self.media_dir)
        return path if path.is_absolute() else BACKEND_DIR.parent / path


settings = Settings()