from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..core.deps import AUTH_HEADERS, get_current_user
from ..db.session import get_db
from ..models import User
from ..schemas.auth import ForgotPassword, Message, RefreshRequest, ResetPassword, Token, VerifyEmail
from ..schemas.user import ChangePassword, UserCreate, UserRead, UserUpdate
from ..services import auth_service, email_verification_service, password_reset_service, user_service

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post(
    "/register",
    response_model=UserRead,          # whitelist: the hash never leaves the server
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Email or mobile number already registered"},422: {"description": "Invalid email, mobile or weak password"}},
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Create a customer account and email a verification link (Episode 034)."""
    user = user_service.register(db, payload)
    email_verification_service.send_verification(db, user)
    return user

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
    return auth_service.issue_tokens(db, user)

@router.get("/me", response_model=UserRead, responses={401: {"description": "Missing, invalid or expired token"}})
def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    """The logged-in user. Our first protected endpoint."""
    return current_user

@router.post("/refresh", response_model=Token, responses={401: {"description": "Invalid, expired or reused refresh token"}})
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Swap a refresh token for a NEW access token AND a new refresh token.
    The old refresh token cannot be used again (rotation)."""
    return auth_service.refresh(db, payload.refresh_token)

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Log out this device: its refresh token stops working.
    The access token still works until it expires (max 15 minutes)."""
    auth_service.logout(db, payload.refresh_token)

@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT,responses={401: {"description": "Missing, invalid or expired token"}})
def logout_all(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Log out everywhere: every refresh token of this user stops working."""
    auth_service.logout_all(db, current_user)
    

@router.patch("/me", response_model=UserRead, responses={401: {"description": "Missing, invalid or expired token"}, 409: {"description": "Mobile number already registered"}})
def update_me(payload: UserUpdate, current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Edit my profile: full name and/or mobile. Send only what changes."""
    return user_service.update_profile(db, current_user, payload)

@router.post("/change-password", response_model=Token, responses={400: {"description": "Current password is incorrect"},401: {"description": "Missing, invalid or expired token"}, 422: {"description": "Weak or unchanged new password"}})
def change_password(payload: ChangePassword, current_user: Annotated[User, Depends(get_current_user)],db: Session = Depends(get_db)):
    """Change my password. All other devices are logged out;
    this device gets a new access + refresh token."""
    return auth_service.change_password(db, current_user, payload)

@router.post("/forgot-password", response_model=Message, status_code=status.HTTP_202_ACCEPTED)
def forgot_password(payload: ForgotPassword, db: Session = Depends(get_db)):
    """Email a one-time reset link. The answer is ALWAYS the same,
    so nobody can use this endpoint to check who has an account."""
    password_reset_service.request_reset(db, payload.email)
    return {"message": password_reset_service.FORGOT_MESSAGE}

@router.post("/reset-password", response_model=Message,responses={400: {"description": "Invalid or expired reset link"},422: {"description": "Weak new password"}})
def reset_password(payload: ResetPassword, db: Session = Depends(get_db)):
    """Set a new password with the token from the email. Logs out every device."""
    password_reset_service.reset_password(db, payload.token, payload.new_password)
    return {"message": "Password has been reset. Please log in with the new password."}

@router.post("/verify-email", response_model=UserRead,responses={400: {"description": "Invalid, used or expired verification link"}})
def verify_email(payload: VerifyEmail, db: Session = Depends(get_db)):
    """Confirm the email with the token from the verification email.
    No login needed: the link itself proves the customer has the inbox."""
    return email_verification_service.verify(db, payload.token)

@router.post("/resend-verification", response_model=Message, status_code=status.HTTP_202_ACCEPTED, responses={401: {"description": "Missing, invalid or expired token"}})
def resend_verification(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Send the verification email again (only for the logged-in user, so
    nobody can flood somebody else's inbox)."""
    return {"message": email_verification_service.resend(db, current_user)}