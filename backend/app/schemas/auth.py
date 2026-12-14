from pydantic import BaseModel
 
 
class Token(BaseModel):
    """The login answer. Field names follow the OAuth2 standard, so Swagger
    and other OAuth2 clients understand it."""
 
    access_token: str
    token_type: str = "bearer"
    expires_in: int          # seconds, so the frontend knows when to log in again