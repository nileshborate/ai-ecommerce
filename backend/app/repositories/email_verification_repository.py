from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..models import EmailVerificationToken

def add(db: Session, token: EmailVerificationToken) -> EmailVerificationToken:
    db.add(token)
    return token

def get_by_hash(db: Session, token_hash: str) -> EmailVerificationToken | None:
    return db.scalar(select(EmailVerificationToken).where(EmailVerificationToken.token_hash == token_hash))

def invalidate_open_for_user(db: Session, user_id: int, now: datetime) -> None:
    # "Send it again" kills the older links: only the newest email works.
    db.execute(
        update(EmailVerificationToken)
        .where(EmailVerificationToken.user_id == user_id, EmailVerificationToken.used_at.is_(None))
        .values(used_at=now)
    )