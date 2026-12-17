from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

class EmailVerificationToken(Base):
    """One "verify your email" link (Episode 034).
    Same shape as PasswordResetToken, but its OWN table: a verification link
    can never be used to reset a password, and it lives longer (24 hours).
    """

    __tablename__ = "email_verification_tokens"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)       # SHA-256, never the token
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self) -> str:
        return f"EmailVerificationToken(id={self.id}, user_id={self.user_id}, used={self.used_at is not None})"
    