from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    """One audit log row, for admins (Episode 037)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    actor_id: int | None
    action: str
    entity_type: str
    entity_id: str | None
    changes: dict | None
    ip_address: str | None
    request_id: str | None
