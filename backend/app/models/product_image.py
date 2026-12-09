from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

class ProductImage(Base):
    """One picture of a product. We store the URL, never the image bytes."""

    __tablename__ = "product_images"
    
    __table_args__ = (
        CheckConstraint("position >= 0", name="ck_product_images_position_not_negative"),
        # Partial unique index: only rows WHERE is_main are indexed,
        # so each product can have at most ONE main image.
        Index(
            "uq_product_images_one_main_per_product",
            "product_id",
            unique=True,
            postgresql_where=text("is_main"),
            sqlite_where=text("is_main"),
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    # CASCADE: delete a product and its image rows go with it.
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(String(500))
    alt_text: Mapped[str | None] = mapped_column(String(200))
    position: Mapped[int] = mapped_column(default=0, server_default="0")
    is_main: Mapped[bool] = mapped_column(default=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    product: Mapped["Product"] = relationship(back_populates="images")
 
    def __repr__(self) -> str:
        return f"ProductImage(id={self.id}, product_id={self.product_id}, main={self.is_main})"