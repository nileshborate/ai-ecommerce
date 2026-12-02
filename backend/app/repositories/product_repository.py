from sqlalchemy import select
from sqlalchemy.orm import Session
 
from ..models import Category, Product

def get(db: Session, product_id: int) -> Product | None:
    # Primary-key lookup: returns the object or None.
    return db.get(Product, product_id)

def get_by_sku(db: Session, sku: str) -> Product | None:
    return db.scalar(select(Product).where(Product.sku == sku))

def list_products(db: Session, *, category: str | None, in_stock: bool | None, limit: int) -> list[Product]:
    stmt = select(Product).order_by(Product.id)
    if category is not None:
        stmt = stmt.join(Product.category).where(Category.slug == category.lower())
    if in_stock is True:
        stmt = stmt.where(Product.stock > 0)
    elif in_stock is False:
        stmt = stmt.where(Product.stock == 0)
    return list(db.scalars(stmt.limit(limit)))

def add(db: Session, product: Product) -> Product:
    db.add(product)
    return product

def delete(db: Session, product: Product) -> None:
    db.delete(product)