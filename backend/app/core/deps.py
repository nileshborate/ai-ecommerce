"""Reusable FastAPI dependencies (Episode 029)."""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..models import User
from ..repositories import user_repository
from .config import settings
from .security import decode_access_token

# Reads "Authorization: Bearer <token>" from the request.
# tokenUrl tells Swagger where the login form is: this adds the Authorize button.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_prefix}/auth/login")

# 401 must say which auth scheme to use (HTTP standard): WWW-Authenticate: Bearer
AUTH_HEADERS = {"WWW-Authenticate": "Bearer"}

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Turn the token into the logged-in User, or stop the request with 401."""
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired", headers=AUTH_HEADERS)
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials", headers=AUTH_HEADERS)
 
    user = user_repository.get(db, int(payload["sub"]))
    # The token can outlive the account: deleted or blocked users are rejected here.
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials", headers=AUTH_HEADERS)
 
    # Episode 031: after a password change, older access tokens stop working at once
    # (not 15 minutes later).
    if user.password_changed_at is not None:
        changed = user.password_changed_at
        changed = changed if changed.tzinfo else changed.replace(tzinfo=timezone.utc)   # SQLite is naive
        if payload["iat"] < changed.timestamp():
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Password changed, please log in again", headers=AUTH_HEADERS)
    return user