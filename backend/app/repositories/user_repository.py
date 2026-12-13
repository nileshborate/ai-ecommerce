from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import User

def get(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)

def get_by_email(db: Session, email: str) -> User | None:
    # Normalize the search value the same way the model stores it.
    return db.scalar(select(User).where(User.email == email.strip().lower()))

def get_by_mobile(db: Session, mobile: str) -> User | None:
    return db.scalar(select(User).where(User.mobile == mobile))

def add(db: Session, user: User) -> User:
    db.add(user)
    return user