from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base


class BackupCode(Base):
    """One-time backup code for two-factor login (Episode 036).

    For the day the admin loses his phone. Like a password, we store only
    a hash: whoever reads the database still cannot log in with it.
    """

    __tablename__ = "backup_codes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    code_hash: Mapped[str] = mapped_column(String(64))          # SHA-256, hex
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # each code works once
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"BackupCode(id={self.id}, user_id={self.user_id}, used={self.used_at is not None})"
