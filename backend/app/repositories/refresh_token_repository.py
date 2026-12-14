from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..models import RefreshToken

def add(db: Session, token: RefreshToken) -> RefreshToken:
    db.add(token)
    return token

def get_by_hash(db: Session, token_hash: str) -> RefreshToken | None:
    return db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))

def revoke_family(db: Session, family_id: str, now: datetime) -> None:
    # One UPDATE for all still-active tokens of this login.
    db.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
    )

def revoke_all_for_user(db: Session, user_id: int, now: datetime) -> None:
    db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
    )

def count_active_for_user(db: Session, user_id: int, now: datetime) -> int:
    return len(db.scalars(
        select(RefreshToken.id).where(
            RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None), RefreshToken.expires_at > now
        )
    ).all())