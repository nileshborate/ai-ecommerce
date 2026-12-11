from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder: app/core/config.py -> parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or backend/.env."""

    app_name: str = "ShopSphere API"
    app_version: str = "0.14.0"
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
    
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()