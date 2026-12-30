from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from ..models import Product
from .category_repository import subtree_ids
from .search_repository import matches_words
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
    if f.brand:
        # Episode 045: any of the chosen brands (OR), case does not matter: boat = boAt
        stmt = stmt.where(func.lower(Product.brand).in_([b.lower() for b in f.brand]))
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
    if f.min_discount is not None:
        # Episode 045: (mrp - price) / mrp * 100 >= 25, written without division: no rounding, no divide-by-zero
        stmt = stmt.where((Product.mrp - Product.price) * 100 >= f.min_discount * Product.mrp)
    if f.q is not None:
        # Episode 048: every word in the name OR the brand ("boat earbuds"), % and _ are escaped
        stmt = stmt.where(*matches_words(f.q))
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
    
    
    
# ---------------------------------------------------------------------------
# Episode 043: queries for the homepage sections (GET /api/v1/home).
# Each one returns a short list: the homepage shows a few products per row.
# ---------------------------------------------------------------------------
def _on_sale_now() -> Select:
    """Active products a shopper can buy right now (in stock)."""
    return select(Product).where(Product.is_active.is_(True), Product.stock > 0)
 
 
def top_deals(db: Session, limit: int) -> list[Product]:
    """Deals of the Day: the biggest discounts (MRP above the price), biggest first."""
    stmt = _on_sale_now().where(Product.mrp > Product.price).order_by(*SORTS[ProductSort.discount]).limit(limit)
    return list(db.scalars(stmt).unique())
 
 
def best_sellers(db: Session, limit: int) -> list[Product]:
    """Best Sellers. We have no orders yet (they come in the checkout phase), so for now the
    most-reviewed products stand in for the most-bought ones. Later this becomes:
    SELECT product_id, SUM(quantity) FROM order_items GROUP BY product_id ORDER BY 2 DESC."""
    stmt = _on_sale_now().order_by(*SORTS[ProductSort.popularity]).limit(limit)
    return list(db.scalars(stmt).unique())
 
def similar(db: Session, product: Product, limit: int) -> list[Product]:
    """Episode 047: Similar Products = same category, closest price first.
    Never the product itself, only what a shopper can buy now (active, in stock).
    Episode 100 replaces this with AI recommendations."""
    stmt = (
        _on_sale_now()
        .where(Product.category_id == product.category_id, Product.id != product.id)
        .order_by(func.abs(Product.price - product.price), Product.rating.desc(), Product.id)
        .limit(limit)
    )
    return list(db.scalars(stmt).unique())
 
 
def get_many(db: Session, ids: list[int]) -> list[Product]:
    """Episode 047: several products by id (Recently Viewed), in the order of `ids`.
    Unknown and hidden (inactive) ids are skipped: the browser may remember old ones."""
    rows = db.scalars(select(Product).where(Product.id.in_(ids), Product.is_active.is_(True))).unique()
    by_id = {p.id: p for p in rows}
    return [by_id[i] for i in ids if i in by_id]   # SQL "IN" has no order: we put it back
 
def new_arrivals(db: Session, limit: int) -> list[Product]:
    """New Arrivals: the newest products first."""
    stmt = _on_sale_now().order_by(*SORTS[ProductSort.newest]).limit(limit)
    return list(db.scalars(stmt).unique())
 
 
def top_brands(db: Session, limit: int) -> list[tuple[str, int]]:
    """Top Brands: brands with the most active products → [(brand, product_count), ...]."""
    count = func.count(Product.id)
    stmt = (
        select(Product.brand, count)
        .where(Product.is_active.is_(True), Product.brand.is_not(None))
        .group_by(Product.brand)
        .order_by(count.desc(), Product.brand)   # same count → alphabetical, so the order never jumps
        .limit(limit)
    )
    return [(brand, n) for brand, n in db.execute(stmt).all()]

# ---------------------------------------------------------------------------
# Episode 045: facets = the numbers next to the filters on a listing page.
# "Boat (4)" means: with all OTHER filters applied, 4 products are Boat.
# So the brand list ignores the brand filter (or ticking one brand would hide all others),
# and the price range ignores the price filter (or the slider could never widen again).
# ---------------------------------------------------------------------------
def brand_facets(db: Session, f: ProductFilters) -> list[tuple[str, int]]:
    """[(brand, product_count), ...] for the current filters, brand filter left out."""
    base = _filtered(f.model_copy(update={"brand": None})).where(Product.brand.is_not(None)).subquery()
    count = func.count(base.c.id)
    stmt = select(base.c.brand, count).group_by(base.c.brand).order_by(count.desc(), base.c.brand)
    return [(brand, n) for brand, n in db.execute(stmt).all()]


def price_bounds(db: Session, f: ProductFilters):
    """(lowest price, highest price) for the current filters, price filter left out."""
    base = _filtered(f.model_copy(update={"min_price": None, "max_price": None})).subquery()
    return db.execute(select(func.min(base.c.price), func.max(base.c.price))).one()
