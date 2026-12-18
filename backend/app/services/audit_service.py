"""The audit log: who changed what, and when (Episode 037).

    audit_service.record(db, "product.updated", actor=admin, entity_type="product",
                         entity_id=product.id, changes=audit_service.diff(before, after))

record() does NOT commit. The row is saved in the SAME transaction as the
change itself: if the change fails and is rolled back, its log row is gone
too, and a saved change always has its log row.
"""
import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from ..core.logging import client_ip_var, request_id_var
from ..models import AuditLog, User
from ..repositories import audit_log_repository as repo

# A log is read by many people and kept for years: it must never hold anything
# that lets somebody log in. Any field whose name contains one of these is hidden.
SENSITIVE = ("password", "token", "secret", "code", "hash", "otp")
HIDDEN = "[hidden]"


def _plain(value):
    """JSON can hold only text, numbers, true/false and null."""
    if isinstance(value, Decimal):
        return str(value)                     # "899.00": exact, no float rounding
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, enum.Enum):
        return value.value
    return value


def _safe_value(key: str, value):
    """Hide the value if the field name sounds secret, else make it JSON-ready."""
    if any(word in key.lower() for word in SENSITIVE):
        return HIDDEN
    return _plain(value)


def _clean(changes: dict) -> dict:
    out = {}
    for key, value in changes.items():
        if isinstance(value, dict) and set(value) == {"old", "new"}:          # from diff()
            out[key] = {"old": _safe_value(key, value["old"]), "new": _safe_value(key, value["new"])}
        else:                                                                 # a plain snapshot
            out[key] = _safe_value(key, value)
    return out


def diff(before: dict, after: dict) -> dict:
    """Only the fields that really changed: {"price": {"old": ..., "new": ...}}."""
    return {key: {"old": before.get(key), "new": value}
            for key, value in after.items() if before.get(key) != value}


def record(db: Session, action: str, *, entity_type: str, entity_id=None,
           actor: User | None = None, changes: dict | None = None) -> AuditLog:
    ip = client_ip_var.get()                  # set by our middleware for every request
    request_id = request_id_var.get()
    return repo.add(db, AuditLog(
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        actor_id=actor.id if actor is not None else None,
        changes=_clean(changes) if changes else None,
        ip_address=None if ip == "-" else ip,
        request_id=None if request_id == "-" else request_id,
    ))


def list_logs(db: Session, **filters):
    return repo.list_logs(db, **filters)
