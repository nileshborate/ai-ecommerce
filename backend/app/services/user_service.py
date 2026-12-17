import logging
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..core.security import DUMMY_HASH, hash_password, verify_and_update, verify_password
from ..models import Role, User
from ..repositories import user_repository as repo
from ..schemas.user import UserCreate, UserUpdate

logger = logging.getLogger("shopsphere.users")

def create_user(db: Session, *, email: str, full_name: str, password: str, mobile: str | None = None,role: Role = Role.CUSTOMER, verified: bool = False) -> User:
    """Create an account. The plain password lives only inside this function."""
    if repo.get_by_email(db, email) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    if mobile is not None and repo.get_by_mobile(db, mobile) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mobile number already registered")
    user = repo.add(db, User(email=email, full_name=full_name, mobile=mobile, role=role,password_hash=hash_password(password),
    # Episode 034: accounts made in the terminal are trusted = verified
    email_verified_at=datetime.now(timezone.utc) if verified else None))
    try:
        db.commit()
    except IntegrityError:
        # Two sign-ups with the same email at the same moment: UNIQUE wins.
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or mobile already registered")
    db.refresh(user)
    logger.info("User created: id=%s role=%s", user.id, user.role)   # id only: no email, never the password
    return user

def register(db: Session, payload: UserCreate) -> User:
    """Public sign-up. The schema already checked format and password rules;
    here we check uniqueness and store the account."""
    return create_user(db, email=payload.email, full_name=payload.full_name, password=payload.password, mobile=payload.mobile)
    
def authenticate(db: Session, email: str, password: str) -> User | None:
    """Return the user if email + password are right, else None.

    Used by the login endpoint in Episode 029. If the stored hash is outdated
    (bcrypt or old Argon2 settings), it is upgraded right here.
    """
    user = repo.get_by_email(db, email)
    if user is None:
        # Still do one slow hash check: otherwise "unknown email" answers much
        # faster than "wrong password", and an attacker can time it to find
        # which emails are registered.
        verify_password(password, DUMMY_HASH)
        return None
    if not user.is_active:
        return None
    valid, new_hash = verify_and_update(password, user.password_hash)
    if not valid:
        return None
    if new_hash is not None:
        user.password_hash = new_hash
        logger.info("Password hash upgraded: id=%s", user.id)
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    return user

def update_profile(db: Session, user: User, payload: UserUpdate) -> User:
    """Change name and/or mobile of the logged-in user (Episode 031).
    exclude_unset=True: only the fields the client really SENT. A field that
    was left out keeps its value; "mobile": null removes the mobile number.
    """
    changes = payload.model_dump(exclude_unset=True)
    new_mobile = changes.get("mobile")
    if new_mobile is not None and new_mobile != user.mobile:
        if repo.get_by_mobile(db, new_mobile) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mobile number already registered")
    for field, value in changes.items():
        setattr(user, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mobile number already registered")
    db.refresh(user)
    logger.info("Profile updated: id=%s fields=%s", user.id, sorted(changes))   # field NAMES only
    return user

def set_role(db: Session, email: str, role: Role) -> User:
    """Make a user admin or customer again (Episode 032).

    Only called from the terminal (backend/app/db/set_role.py), never from
    the public API: whoever can run commands on the server is trusted.
    """
    user = repo.get_by_email(db, email.strip().lower())
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.role = role
    db.commit()
    db.refresh(user)
    logger.warning("Role changed: id=%s role=%s", user.id, user.role)   # WARNING: worth noticing in logs
    return user