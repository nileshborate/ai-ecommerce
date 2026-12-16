from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..models import PasswordResetToken


def add(db: Session, token: PasswordResetToken) -> PasswordResetToken:
    db.add(token)
    return token

def get_by_hash(db: Session, token_hash: str) -> PasswordResetToken | None:
    return db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash))

def invalidate_open_for_user(db: Session, user_id: int, now: datetime) -> None:
    # A new request kills older links: only the newest email works.
    db.execute(
        update(PasswordResetToken)
        .where(PasswordResetToken.user_id == user_id, PasswordResetToken.used_at.is_(None))
        .values(used_at=now)
    )