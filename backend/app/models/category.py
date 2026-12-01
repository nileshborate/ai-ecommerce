from datetime import datetime
 
from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
 
from ..db.base import Base


class Category(Base):
    __tablename__ = "categories"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # One category has many products
    products: Mapped[list["Product"]] = relationship(back_populates="category")
    
    def __repr__(self) -> str:
        return f"Category(id={self.id}, name={self.name!r})"