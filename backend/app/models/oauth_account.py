from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

class OAuthAccount(Base):
    """A login from another provider (Google) linked to one of OUR users (Episode 035).
    We store WHO the user is at Google (the "sub", a stable id that never
    changes), never a Google password or Google token.
    One user can have several providers later (Google, GitHub, ...).
    """

    __tablename__ = "oauth_accounts"
    __table_args__ = (
        # The same Google account can be linked to only ONE ShopSphere user ...
        UniqueConstraint("provider", "provider_user_id"),
        # ... and one ShopSphere user has at most one Google account.
        UniqueConstraint("user_id", "provider"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(20))              # "google"
    provider_user_id: Mapped[str] = mapped_column(String(255))     # Google "sub"
    # The email Google gave at link time. Our users.email stays the main one.
    email: Mapped[str] = mapped_column(String(254))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"OAuthAccount(id={self.id}, user_id={self.user_id}, provider={self.provider!r})"