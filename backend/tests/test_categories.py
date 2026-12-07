from decimal import Decimal
 
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app.models import Category, Product

def test_list_categories_empty(client):
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.json() == []

def test_list_categories_sorted_by_name(client, db):
    db.add_all([Category(name="Stationery", slug="stationery"), Category(name="Electronics", slug="electronics")])
    db.commit()
    names = [c["name"] for c in client.get("/categories").json()]
    assert names == ["Electronics", "Stationery"]

def test_product_sku_must_be_unique(db):
    cat = Category(name="Electronics", slug="electronics")
    db.add(cat)
    db.commit()
    db.add(Product(sku="MOUSE-001", name="Mouse", price=Decimal("799"), mrp=Decimal("799"), category=cat))
    db.commit()
    db.add(Product(sku="MOUSE-001", name="Another mouse", price=Decimal("899"), mrp=Decimal("899"), category=cat))
    with pytest.raises(IntegrityError):
        db.commit()


def test_product_price_must_be_positive(db):
    cat = Category(name="Electronics", slug="electronics")
    db.add(Product(sku="FREE-001", name="Free item", price=Decimal("0"), mrp=Decimal("1"), category=cat))
    with pytest.raises(IntegrityError):
        db.commit()

def test_product_brand_is_optional(db):
    cat = Category(name="Stationery", slug="stationery")
    db.add(Product(sku="NOTE-001", name="Notebook", price=Decimal("149"), mrp=Decimal("149"), category=cat))
    db.add(Product(sku="PEN-001", name="Gel Pen", price=Decimal("20"), mrp=Decimal("20"), brand="Cello", category=cat))
    db.commit()
    brands = {p.sku: p.brand for p in db.scalars(select(Product))}
    assert brands == {"NOTE-001": None, "PEN-001": "Cello"}