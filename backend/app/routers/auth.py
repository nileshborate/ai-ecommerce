from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.deps import AUTH_HEADERS, get_current_user
from ..core.security import create_access_token
from ..db.session import get_db
from ..models import User
from ..schemas.auth import Token
from ..schemas.user import UserCreate, UserRead
from ..services import user_service

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post(
    "/register",
    response_model=UserRead,          # whitelist: the hash never leaves the server
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Email or mobile number already registered"},422: {"description": "Invalid email, mobile or weak password"}},
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Create a customer account."""
    return user_service.register(db, payload)

@router.post("/login", response_model=Token, responses={401: {"description": "Invalid email or password"}})
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    """Log in with email + password and get an access token.

    OAuth2 says the form field is called "username": we put the EMAIL in it.
    It is a form (not JSON) so the Swagger Authorize button can use it.
    """
    user = user_service.authenticate(db, form.username, form.password)
    if user is None:
        # One message for wrong email AND wrong password: no hint for attackers.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password", headers=AUTH_HEADERS)
    return Token(
        access_token=create_access_token(user.id),
        expires_in=settings.access_token_expire_minutes * 60,
    )

@router.get("/me", response_model=UserRead, responses={401: {"description": "Missing, invalid or expired token"}})
def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    """The logged-in user. Our first protected endpoint."""
    return current_user