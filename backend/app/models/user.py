from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Integer, String, func, true
from sqlalchemy.orm import Mapped, mapped_column, validates

from ..db.base import Base

class Role(StrEnum):
    """Who may do what (Episode 032). A StrEnum IS a str: Role.ADMIN == "admin"."""

    CUSTOMER = "customer"   # every sign-up: shop, cart, orders
    ADMIN = "admin"         # manages products, categories and images
    
class User(Base):
    """A ShopSphere account. Roles (customer / admin / staff) come in Episode 032."""

    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    # 254 = the longest valid email address. UNIQUE: one account per email.
    email: Mapped[str] = mapped_column(String(254), unique=True)
    full_name: Mapped[str] = mapped_column(String(120))
    # Optional. UNIQUE still allows many NULLs (users without a mobile number).
    mobile: Mapped[str | None] = mapped_column(String(15), unique=True)
    # Only the hash. 255 leaves room for Argon2 settings and future algorithms.
    # Episode 035: None = "Google-only" account (no password yet).
    password_hash: Mapped[str | None] = mapped_column(String(255))
    # Block an account without deleting it (orders and history stay).
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    # Episode 032. Stored in the DATABASE (not trusted from the token):
    # a demoted admin loses access on the very next request.
    role: Mapped[str] = mapped_column(String(20), default=Role.CUSTOMER, server_default=Role.CUSTOMER.value)
    # Episode 034: set when the customer clicks the link in the verification email.
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Episode 036: two-factor login (TOTP).
    # The secret is ENCRYPTED, not hashed: the server must read it again to
    # compute the 6-digit code. Set by /2fa/setup, active only after /2fa/enable.
    totp_secret: Mapped[str | None] = mapped_column(String(255))
    totp_enabled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # The last 30-second window that was used: the same code cannot be used twice.
    totp_last_step: Mapped[int | None] = mapped_column(Integer)
    # Episode 031: access tokens issued BEFORE this moment are rejected.
    password_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    @validates("email")
    def _normalize_email(self, key: str, value: str) -> str:
        # "Nilesh@Gmail.com " and "nilesh@gmail.com" are the same person:
        # store one form, so the UNIQUE constraint really protects us.
        return value.strip().lower()

    @validates("role")
    def _check_role(self, key: str, value: str) -> str:
        # A typo like "admn" must fail loudly, not create a strange new role.
        return Role(value).value
    
    def __repr__(self) -> str:
        # Never put password_hash in repr: it would end up in logs and tracebacks.
        return f"User(id={self.id}, email={self.email!r})"


