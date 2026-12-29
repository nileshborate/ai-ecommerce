from datetime import datetime
from decimal import Decimal
 
from sqlalchemy import JSON, CheckConstraint, DateTime, ForeignKey, Numeric, String, Text, func, text, true
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
 
from ..db.base import Base

# JSONB on PostgreSQL (binary JSON: faster, can be indexed), plain JSON elsewhere —
# the migration tests run on SQLite, which has no JSONB.
JSON_LIST = JSON().with_variant(JSONB(), "postgresql")

class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_price_positive"),
        CheckConstraint("stock >= 0", name="ck_products_stock_not_negative"),
        CheckConstraint("mrp >= price", name="ck_products_mrp_gte_price"),
        CheckConstraint("rating >= 0 AND rating <= 5", name="ck_products_rating_range"),
        CheckConstraint("rating_count >= 0", name="ck_products_rating_count_not_negative"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    # Episode 047: bullet points and the specifications table, stored as JSON.
    # specifications is a LIST of {"name": ..., "value": ...}, not one big object: PostgreSQL's JSONB
    # sorts the keys of an object, a list keeps the order the admin typed. Episode 115 moves the
    # specifications into their own product_specs table (filters per category).
    highlights: Mapped[list[str]] = mapped_column(JSON_LIST, default=list, server_default=text("'[]'"))
    specifications: Mapped[list[dict]] = mapped_column(JSON_LIST, default=list, server_default=text("'[]'"))
    brand: Mapped[str | None] = mapped_column(String(80))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), index=True)
    # MRP = Maximum Retail Price printed on the box. price = our selling price.
    mrp: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    # Average customer rating 0.0–5.0 (reviews come later) and how many ratings.
    rating: Mapped[Decimal] = mapped_column(Numeric(2, 1), default=0, server_default="0", index=True)
    rating_count: Mapped[int] = mapped_column(default=0, server_default="0")
    stock: Mapped[int] = mapped_column(default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    
     # Many products belong to one category
     # lazy="joined": load the category in the same SELECT (one query, no extra round trip).
    category: Mapped["Category"] = relationship(back_populates="products", lazy="joined")
    
    # One product has many images, in display order.
    # selectin: images of a whole page load in ONE extra query (no N+1 problem).
    # delete-orphan: an image removed from the list is deleted from the table.
    images: Mapped[list["ProductImage"]] = relationship(
        back_populates="product",
        order_by="ProductImage.position",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self) -> str:
        return f"Product(id={self.id}, sku={self.sku!r})"