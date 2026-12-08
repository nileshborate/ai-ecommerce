"""Load the demo catalog. Safe to run many times (idempotent).
 
Run from the repository root:
    python -m backend.app.db.seed
"""
from sqlalchemy import select
from sqlalchemy.orm import Session
 
from ..models import Category, Product
from .seed_data import CATEGORIES, demo_products
from .session import SessionLocal

def seed(db: Session) -> dict[str, int]:
    """Insert what is missing, update what exists. Matching by slug / SKU, never by id."""
    stats = {"categories_created": 0, "products_created": 0, "products_updated": 0}
    
    categories = {c.slug: c for c in db.scalars(select(Category))}
    for name, slug in CATEGORIES:
        if slug not in categories:
            categories[slug] = Category(name=name, slug=slug)
            db.add(categories[slug])
            stats["categories_created"] += 1
    db.flush()   # new categories get their ids now
    
    existing = {p.sku: p for p in db.scalars(select(Product))}
    for data in demo_products():
        data = dict(data)
        data["category_id"] = categories[data.pop("category_slug")].id
        product = existing.get(data["sku"])
        if product is None:
            db.add(Product(**data))
            stats["products_created"] += 1
        else:
            for field, value in data.items():
                setattr(product, field, value)
            stats["products_updated"] += 1

    db.commit()   # one transaction: all or nothing
    return stats

def main() -> None:
    with SessionLocal() as db:
        stats = seed(db)
    print("Seed complete:", ", ".join(f"{k}={v}" for k, v in stats.items()))

if __name__ == "__main__":
    main()