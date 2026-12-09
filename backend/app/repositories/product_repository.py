from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from ..models import Product
from .category_repository import subtree_ids
from ..schemas.product import ProductFilters, ProductSort

# Every sort ends with Product.id, so rows with the same price never jump between pages.
SORTS = {
    ProductSort.newest: [Product.created_at.desc(), Product.id.desc()],
    ProductSort.price_asc: [Product.price.asc(), Product.id],
    ProductSort.price_desc: [Product.price.desc(), Product.id],
    ProductSort.rating: [Product.rating.desc(), Product.rating_count.desc(), Product.id],
    ProductSort.popularity: [Product.rating_count.desc(), Product.id],
    ProductSort.discount: [((Product.mrp - Product.price) / Product.mrp).desc(), Product.id],
}

def get(db: Session, product_id: int) -> Product | None:
    # Primary-key lookup: returns the object or None.
    return db.get(Product, product_id)

def get_by_sku(db: Session, sku: str) -> Product | None:
    return db.scalar(select(Product).where(Product.sku == sku))

def _filtered(f: ProductFilters) -> Select:
    """SELECT products WHERE ... (filters only, no sort, no page)."""
    stmt = select(Product).where(Product.is_active.is_(True))   # the store shows active products only
    if f.category is not None:
        # Electronics also shows products of Audio, Computer Accessories, ... (all subcategories)
        stmt = stmt.where(Product.category_id.in_(subtree_ids(f.category.lower())))
    if f.brand is not None:
        stmt = stmt.where(func.lower(Product.brand) == f.brand.lower())
    if f.min_price is not None:
        stmt = stmt.where(Product.price >= f.min_price)
    if f.max_price is not None:
        stmt = stmt.where(Product.price <= f.max_price)
    if f.min_rating is not None:
        stmt = stmt.where(Product.rating >= f.min_rating)
    if f.in_stock is True:
        stmt = stmt.where(Product.stock > 0)
    elif f.in_stock is False:
        stmt = stmt.where(Product.stock == 0)
    if f.q is not None:
        stmt = stmt.where(Product.name.ilike(f"%{f.q}%"))   # bound parameter: safe from SQL injection
    return stmt

def list_products(db: Session, f: ProductFilters) -> tuple[list[Product], int]:
    """One page of products + the total number of matching products."""
    stmt = _filtered(f)
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    page_stmt = stmt.order_by(*SORTS[f.sort]).offset((f.page - 1) * f.size).limit(f.size)
    return list(db.scalars(page_stmt).unique()), total

def add(db: Session, product: Product) -> Product:
    db.add(product)
    return product

def delete(db: Session, product: Product) -> None:
    db.delete(product)