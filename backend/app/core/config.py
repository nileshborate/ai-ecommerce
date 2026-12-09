from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder: app/core/config.py -> parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or backend/.env."""

    app_name: str = "ShopSphere API"
    app_version: str = "0.12.0"
    app_description: str = "AI Ecommerce course — backend foundation"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://shopsphere_user:change-me@localhost:5432/shopsphere"
    # Episode 024: a SEPARATE database for automated tests (name must end with "_test").
    # Empty = tests use an in-memory SQLite database instead.
    test_database_url: str = ""
    
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()