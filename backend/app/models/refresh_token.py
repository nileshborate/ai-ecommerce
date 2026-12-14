from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

class RefreshToken(Base):
    """One refresh token = one logged-in device (Episode 030).

    We store only a SHA-256 HASH of the token, like a password: if this table
    leaks, the attacker cannot use the stored values to log in.
    """

    __tablename__ = "refresh_tokens"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    # CASCADE: delete a user and all his sessions go with him.
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    # All tokens created by rotation from ONE login share a family id.
    # If an old token of the family is used again, we revoke the whole family.
    family_id: Mapped[str] = mapped_column(String(32), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self) -> str:
        # Never the hash in logs.
        return f"RefreshToken(id={self.id}, user_id={self.user_id}, revoked={self.revoked_at is not None})"