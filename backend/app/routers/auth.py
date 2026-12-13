from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..schemas.user import UserCreate, UserRead
from ..services import user_service

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post(
    "/register",
    response_model=UserRead,          # whitelist: the hash never leaves the server
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Email or mobile number already registered"}, 422: {"description": "Invalid email, mobile or weak password"}},
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Create a customer account. Log in comes in Episode 029."""
    return user_service.register(db, payload)