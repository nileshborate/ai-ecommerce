from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import AuditLog


def add(db: Session, entry: AuditLog) -> AuditLog:
    db.add(entry)          # no commit: saved together with the change it describes
    return entry


def list_logs(db: Session, *, entity_type: str | None = None, entity_id: str | None = None,
              actor_id: int | None = None, action: str | None = None,
              page: int = 1, size: int = 20) -> tuple[list[AuditLog], int]:
    query = select(AuditLog)
    if entity_type:
        query = query.where(AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.where(AuditLog.entity_id == entity_id)
    if actor_id:
        query = query.where(AuditLog.actor_id == actor_id)
    if action:
        query = query.where(AuditLog.action == action)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(query.order_by(AuditLog.id.desc()).offset((page - 1) * size).limit(size)).all()
    return list(rows), total
