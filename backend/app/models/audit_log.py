from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base


class AuditLog(Base):
    """Who did what, and when (Episode 037).

    One row per important action: a price change, a deleted product, a
    failed login. Rows are only ever ADDED, never changed: a log you can
    edit proves nothing.
    NEVER stored here: passwords, tokens, codes, secrets (see audit_service).
    """

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    # SET NULL: deleting a user must not delete the history of what he did.
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action: Mapped[str] = mapped_column(String(50), index=True)          # "product.updated", "login.failed"
    entity_type: Mapped[str] = mapped_column(String(40))                 # "product", "user"
    entity_id: Mapped[str | None] = mapped_column(String(40))            # text: ids of any kind fit
    changes: Mapped[dict | None] = mapped_column(JSON)                   # {"price": {"old": "999.00", "new": "899.00"}}
    ip_address: Mapped[str | None] = mapped_column(String(45))           # 45 = longest IPv6 text
    request_id: Mapped[str | None] = mapped_column(String(64))           # find the matching log lines

    __table_args__ = (Index("ix_audit_logs_entity", "entity_type", "entity_id"),)   # "history of product 7"

    def __repr__(self) -> str:
        return f"AuditLog(id={self.id}, action={self.action!r}, entity={self.entity_type}:{self.entity_id})"
