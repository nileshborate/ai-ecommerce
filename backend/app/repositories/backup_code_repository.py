from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ..models import BackupCode


def replace_all(db: Session, user_id: int, code_hashes: list[str]) -> None:
    """New set of codes: the old ones (used or not) stop working."""
    db.execute(delete(BackupCode).where(BackupCode.user_id == user_id))
    db.add_all(BackupCode(user_id=user_id, code_hash=h) for h in code_hashes)


def get_unused(db: Session, user_id: int, code_hash: str) -> BackupCode | None:
    return db.scalar(select(BackupCode).where(
        BackupCode.user_id == user_id, BackupCode.code_hash == code_hash, BackupCode.used_at.is_(None)))


def count_unused(db: Session, user_id: int) -> int:
    return db.scalar(select(func.count()).select_from(BackupCode).where(
        BackupCode.user_id == user_id, BackupCode.used_at.is_(None)))


def mark_used(code: BackupCode, now: datetime) -> None:
    code.used_at = now
