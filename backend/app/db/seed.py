"""Load the demo catalog. Safe to run many times (idempotent).
Run from the repository root:
    python -m backend.app.db.seed
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Category, Product, ProductImage, Review, ReviewVote, User
from ..repositories import review_repository
from ..services.review_service import refresh_product_rating
from .seed_data import CATEGORIES, REVIEWERS, demo_images, demo_products, demo_reviews
from .session import SessionLocal

def seed(db: Session) -> dict[str, int]:
    """Insert what is missing, update what exists. Matching by slug / SKU, never by id."""
    stats = {"categories_created": 0, "products_created": 0, "products_updated": 0,"images_created": 0}
    
    categories = {c.slug: c for c in db.scalars(select(Category))}
    for name, slug, parent_slug in CATEGORIES:
        if slug not in categories:
            categories[slug] = Category(name=name, slug=slug)
            db.add(categories[slug])
            stats["categories_created"] += 1
        # Set the parent through the relationship: works before the parent has an id.
        categories[slug].parent = categories[parent_slug] if parent_slug else None
    db.flush()   # new categories get their ids now
    
    existing = {p.sku: p for p in db.scalars(select(Product))}
    for data in demo_products():
        data = dict(data)
        data["category_id"] = categories[data.pop("category_slug")].id
        product = existing.get(data["sku"])
        if product is None:
            product = Product(**data)
            db.add(product)
            stats["products_created"] += 1
        else:
            for field, value in data.items():
                setattr(product, field, value)
            stats["products_updated"] += 1
        # Images only for products that have none: never duplicates, never touches your own images.
        if not product.images:
            for position, img in enumerate(demo_images(product.sku, product.name)):
                product.images.append(ProductImage(**img, position=position, is_main=position == 0))
                stats["images_created"] += 1

    seed_reviews(db, stats, {d["sku"] for d in demo_products()})   # Episode 049
    db.commit()   # one transaction: all or nothing
    return stats


def seed_reviews(db: Session, stats: dict[str, int], demo_skus: set[str]) -> None:
    """Episode 049: demo reviewers, reviews and helpful votes. Only what is missing is added.

    Only the DEMO products get demo reviews: your own products are never touched.
    """
    stats.update(reviewers_created=0, reviews_created=0, votes_created=0)
    users = []
    for full_name, email in REVIEWERS:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(email=email, full_name=full_name, password_hash=None)   # cannot log in
            db.add(user)
            stats["reviewers_created"] += 1
        users.append(user)
    db.flush()   # new users get their ids

    now = datetime.now(timezone.utc)
    for product in db.scalars(select(Product).where(Product.sku.in_(demo_skus))):
        for data in demo_reviews(product.sku, product.rating):
            author = users[data["reviewer"]]
            review = review_repository.get_by_user(db, product.id, author.id)
            if review is None:
                review = Review(product_id=product.id, user_id=author.id, rating=data["rating"],
                                title=data["title"], body=data["body"],
                                is_verified_purchase=data["is_verified_purchase"],
                                created_at=now - timedelta(days=data["days_ago"]))
                db.add(review)
                db.flush()
                stats["reviews_created"] += 1
            for v in data["voters"]:
                if review_repository.get_vote(db, review.id, users[v].id) is None:
                    db.add(ReviewVote(review_id=review.id, user_id=users[v].id))
                    stats["votes_created"] += 1
            db.flush()
            review.helpful_count = review_repository.count_votes(db, review.id)
        # The product rating is now the REAL average of its reviews (no reviews → 0.0, 0)
        refresh_product_rating(db, product)

def main() -> None:
    with SessionLocal() as db:
        stats = seed(db)
    print("Seed complete:", ", ".join(f"{k}={v}" for k, v in stats.items()))

if __name__ == "__main__":
    main()