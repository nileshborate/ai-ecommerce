from pydantic import BaseModel, ConfigDict, Field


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