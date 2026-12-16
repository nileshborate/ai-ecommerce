from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

class PasswordResetToken(Base):
    """One "forgot password" link (Episode 033).
    Like refresh tokens, only a SHA-256 HASH is stored: someone who reads
    this table cannot use the values to reset anybody's password.
    """

    __tablename__ = "password_reset_tokens"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))   # short: 30 minutes
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # set = link is dead
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self) -> str:
        return f"PasswordResetToken(id={self.id}, user_id={self.user_id}, used={self.used_at is not None})"