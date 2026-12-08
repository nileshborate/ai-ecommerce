"""Seed script and test-database safety (Episode 024)."""
import pytest
from sqlalchemy import func, select

from backend.app.db.seed import seed
from backend.app.models import Category, Product

from conftest import check_safe_test_database


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_seed_loads_demo_catalog(db):
    stats = seed(db)
    assert stats == {"categories_created": 6, "products_created": 120, "products_updated": 0}
    assert (count(db, Category), count(db, Product)) == (6, 120)


def test_seed_is_safe_to_run_twice(db):
    seed(db)
    stats = seed(db)
    assert stats == {"categories_created": 0, "products_created": 0, "products_updated": 120}
    assert (count(db, Category), count(db, Product)) == (6, 120)   # no duplicates


def test_seed_keeps_existing_products(db):
    electronics = Category(name="Electronics", slug="electronics")
    db.add(electronics)
    db.flush()
    db.add(Product(sku="MOUSE-001", name="Wireless Mouse", price=799, mrp=999, category_id=electronics.id))
    db.commit()
    seed(db)
    assert count(db, Product) == 121
    assert db.scalar(select(Product).where(Product.sku == "MOUSE-001")).price == 799


def test_seeded_products_follow_store_rules(client, db):
    seed(db)
    body = client.get("/products?size=50&sort=price_asc").json()
    assert body["total"] == 120
    assert all(float(p["mrp"]) >= float(p["price"]) for p in body["items"])
    assert all(0 <= float(p["rating"]) <= 5 for p in body["items"])
    assert client.get("/products?category=books").json()["total"] == 20


@pytest.mark.parametrize("url", [
    "postgresql+psycopg://user:pw@localhost:5432/shopsphere",        # development database
    "postgresql+psycopg://user:pw@localhost:5432/shopsphere_prod",
])
def test_unsafe_test_database_is_refused(url):
    with pytest.raises(RuntimeError):
        check_safe_test_database(url)
