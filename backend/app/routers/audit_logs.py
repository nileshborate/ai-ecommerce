import math

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.deps import ADMIN_ONLY
from ..db.session import get_db
from ..schemas.audit_log import AuditLogRead
from ..schemas.common import Page
from ..services import audit_service

router = APIRouter(prefix="/audit-logs", tags=["Audit log"])


@router.get("", response_model=Page[AuditLogRead], **ADMIN_ONLY)
def list_audit_logs(
    entity_type: str | None = Query(default=None, max_length=40, description="e.g. product, user"),
    entity_id: str | None = Query(default=None, max_length=40, description="e.g. 7 → the history of product 7"),
    actor_id: int | None = Query(default=None, gt=0, description="everything one user did"),
    action: str | None = Query(default=None, max_length=50, description="e.g. product.updated, login.failed"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Who did what, and when (Episode 037). Admins only. Newest first.
    Read-only: there is no endpoint to change or delete a log row."""
    items, total = audit_service.list_logs(db, entity_type=entity_type, entity_id=entity_id,
                                           actor_id=actor_id, action=action, page=page, size=size)
    return Page[AuditLogRead](items=[AuditLogRead.model_validate(i) for i in items], total=total,
                              page=page, size=size, pages=math.ceil(total / size))
