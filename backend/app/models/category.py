from datetime import datetime
 
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
 
from ..db.base import Base


class Category(Base):
    __tablename__ = "categories"
    
    __table_args__ = (
        # A category can never be its own parent.
        CheckConstraint("parent_id IS NULL OR parent_id <> id", name="ck_categories_not_own_parent"),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    # Self-referencing foreign key: the parent is a row in the SAME table.
    # NULL = top-level category. RESTRICT = a parent with children cannot be deleted.
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # remote_side=id tells SQLAlchemy which side is the parent ("many children -> one parent").
    parent: Mapped["Category | None"] = relationship(back_populates="children", remote_side=[id])
    children: Mapped[list["Category"]] = relationship(back_populates="parent", order_by="Category.name")
    
    # One category has many products
    products: Mapped[list["Product"]] = relationship(back_populates="category")
    
    def __repr__(self) -> str:
        return f"Category(id={self.id}, name={self.name!r})"