"""Episode 049: ratings & reviews, and the "Was this helpful?" votes."""
from datetime import datetime
from enum import StrEnum
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, SmallInteger, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
 
from ..db.base import Base
 
 
class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        # ONE review per customer per product. The DATABASE enforces it: even if our code
        # has a bug, or two requests arrive at the same moment, the second INSERT fails.
        UniqueConstraint("product_id", "user_id", name="uq_reviews_one_per_user_per_product"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_reviews_rating_range"),
        CheckConstraint("helpful_count >= 0", name="ck_reviews_helpful_count_not_negative"),
        # The product page asks: "reviews of product 5, newest first" → one index for both.
        Index("ix_reviews_product_created", "product_id", "created_at"),
    )
 
    id: Mapped[int] = mapped_column(primary_key=True)
    # CASCADE: delete a product (or an account) and its reviews go with it.
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    rating: Mapped[int] = mapped_column(SmallInteger)          # 1–5 whole stars
    title: Mapped[str] = mapped_column(String(100))
    body: Mapped[str] = mapped_column(Text)
    # True when the customer really bought (and received) this product.
    # Orders arrive in Episode 059: then checkout sets it. Until then only the demo data has it.
    is_verified_purchase: Mapped[bool] = mapped_column(default=False, server_default=text("false"))
    # A COPY of COUNT(review_votes): sorting by "most helpful" must not count rows every time.
    helpful_count: Mapped[int] = mapped_column(default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
 
    user: Mapped["User"] = relationship()
    # Episode 050: delete a review → its photo ROWS go too (the files are deleted by the service)
    photos: Mapped[list["ReviewPhoto"]] = relationship(back_populates="review", cascade="all, delete-orphan",order_by="ReviewPhoto.id")
 
    def __repr__(self) -> str:
        return f"Review(id={self.id}, product_id={self.product_id}, rating={self.rating})"
 
 
class ReviewVote(Base):
    """One row = one person found one review helpful.
 
    The PRIMARY KEY is (review_id, user_id): the same person cannot vote twice for the
    same review — the database refuses the second row. No vote counting in the browser.
    """
 
    __tablename__ = "review_votes"
 
    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class PhotoStatus(StrEnum):
    """Episode 050: the moderation flag. New photos wait for an admin."""
 
    pending = "pending"      # uploaded, NOT shown to shoppers yet
    approved = "approved"    # shown in the gallery and under the review
    rejected = "rejected"    # never shown (off-topic, private, offensive)
 
 
class ReviewPhoto(Base):
    """Episode 050: a photo a customer added to their review."""
 
    __tablename__ = "review_photos"
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'approved', 'rejected')", name="ck_review_photos_status"),
    )
 
    id: Mapped[int] = mapped_column(primary_key=True)
    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id", ondelete="CASCADE"), index=True)
    # The name in storage: a random name WE choose, e.g. "reviews/3f9c…e1.jpg". Never the user's file name.
    storage_key: Mapped[str] = mapped_column(String(200), unique=True)
    content_type: Mapped[str] = mapped_column(String(50))
    size_bytes: Mapped[int]
    width: Mapped[int]
    height: Mapped[int]
    status: Mapped[str] = mapped_column(String(20), default=PhotoStatus.pending,
                                        server_default=PhotoStatus.pending.value, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
 
    review: Mapped["Review"] = relationship(back_populates="photos")