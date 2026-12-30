"""Episode 048: database queries for the search box (suggestions) and the "no results" help."""
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session
 
from ..models import Category, Product
 
MAX_WORDS = 5   # "boat wireless earbuds black" is 4 words; more is not a real search
 
 
def contains(term: str) -> str:
    """LIKE pattern for "contains term".
 
    % and _ are WILDCARDS in LIKE: a search for "100%" or "usb_c" must look for those
    characters, not match everything. So we escape them (and the escape character itself).
    """
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"
 
 
def words(q: str) -> list[str]:
    """ "  Boat   Earbuds " → ["Boat", "Earbuds"] (at most MAX_WORDS words)."""
    return q.split()[:MAX_WORDS]
 
 
def matches_words(q: str):
    """EVERY word must be in the name OR the brand: "boat earbuds" finds "boAt Airdopes Earbuds".
 
    ilike = LIKE without caring about upper/lower case. The value goes to the database
    as a bound parameter, so this is safe from SQL injection.
    """
    return [
        or_(Product.name.ilike(contains(w), escape="\\"), Product.brand.ilike(contains(w), escape="\\"))
        for w in words(q)
    ]
 
 
def suggest_products(db: Session, q: str, limit: int) -> list[Product]:
    """Products for the dropdown. Names that START with the text come first, then the best rated."""
    starts_first = case((Product.name.ilike(f"{q.strip()}%"), 0), else_=1)
    stmt = (
        select(Product)
        .where(Product.is_active.is_(True), *matches_words(q))
        .order_by(starts_first, Product.rating.desc(), Product.rating_count.desc(), Product.id)
        .limit(limit)
    )
    return list(db.scalars(stmt).unique())
 
 
def suggest_categories(db: Session, q: str, limit: int) -> list[Category]:
    stmt = (
        select(Category)
        .where(Category.name.ilike(contains(q.strip()), escape="\\"))
        .order_by(Category.name)
        .limit(limit)
    )
    return list(db.scalars(stmt))
 
 
def suggest_brands(db: Session, q: str, limit: int) -> list[str]:
    """Brands that contain the text, the brand with the most products first."""
    count = func.count(Product.id)
    stmt = (
        select(Product.brand)
        .where(Product.is_active.is_(True), Product.brand.ilike(contains(q.strip()), escape="\\"))
        .group_by(Product.brand)
        .order_by(count.desc(), Product.brand)
        .limit(limit)
    )
    return list(db.scalars(stmt))
 
 
def popular_categories(db: Session, limit: int) -> list[tuple[Category, int]]:
    """Categories with the most active products → [(category, product_count), ...]."""
    count = func.count(Product.id)
    stmt = (
        select(Category, count)
        .join(Product, Product.category_id == Category.id)
        .where(Product.is_active.is_(True))
        .group_by(Category.id)
        .order_by(count.desc(), Category.name)
        .limit(limit)
    )
    return [(category, n) for category, n in db.execute(stmt).all()]