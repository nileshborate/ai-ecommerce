"""Seed script and test-database safety (Episode 024, tree + images in 025)."""
import pytest
from sqlalchemy import func, select

from backend.app.db.seed import seed
from backend.app.models import Category, Product, ProductImage, Review

from conftest import check_safe_test_database


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_seed_loads_demo_catalog(db):
    stats = seed(db)
    assert stats == {"categories_created": 8, "products_created": 120, "products_updated": 0, "images_created": 240,
                     "reviewers_created": 12, "reviews_created": 481, "votes_created": 1185}   # Episode 049
    assert (count(db, Category), count(db, Product), count(db, ProductImage)) == (8, 120, 240)


def test_seed_is_safe_to_run_twice(db):
    seed(db)
    stats = seed(db)
    assert stats == {"categories_created": 0, "products_created": 0, "products_updated": 120, "images_created": 0,
                     "reviewers_created": 0, "reviews_created": 0, "votes_created": 0}
    assert (count(db, Category), count(db, Product), count(db, ProductImage)) == (8, 120, 240)   # no duplicates


def test_seed_keeps_existing_products(db):
    electronics = Category(name="Electronics", slug="electronics")
    db.add(electronics)
    db.flush()
    db.add(Product(sku="MOUSE-001", name="Wireless Mouse", price=799, mrp=999, category_id=electronics.id))
    db.commit()
    seed(db)
    assert count(db, Product) == 121
    mouse = db.scalar(select(Product).where(Product.sku == "MOUSE-001"))
    assert mouse.price == 799
    assert count(db, Review) == 481 and mouse.rating_count == 0   # Episode 049: your products get no demo reviews


def test_seeded_products_follow_store_rules(client, db):
    seed(db)
    body = client.get("/products?size=50&sort=price_asc").json()
    assert body["total"] == 120
    assert all(float(p["mrp"]) >= float(p["price"]) for p in body["items"])
    assert all(0 <= float(p["rating"]) <= 5 for p in body["items"])
    assert client.get("/products?category=books").json()["total"] == 20
    # Electronics products live in Audio / Computer Accessories, found through the tree.
    assert client.get("/products?category=electronics").json()["total"] == 20
    assert client.get("/products?category=audio").json()["total"] == 4
    assert all(p["main_image_url"] for p in body["items"])


@pytest.mark.parametrize("url", [
    "postgresql+psycopg://user:pw@localhost:5432/shopsphere",        # development database
    "postgresql+psycopg://user:pw@localhost:5432/shopsphere_prod",
])
def test_unsafe_test_database_is_refused(url):
    with pytest.raises(RuntimeError):
        check_safe_test_database(url)


def test_seeded_ratings_come_from_the_reviews(client, db):
    """Episode 049: after the seed, every product's rating IS the average of its reviews."""
    seed(db)
    for product in db.scalars(select(Product)).all()[:20]:
        summary = client.get(f"/products/{product.id}/reviews/summary").json()
        assert summary["count"] == product.rating_count
        assert summary["average"] == str(product.rating)
