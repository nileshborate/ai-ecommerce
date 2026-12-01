from decimal import Decimal
 
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
 
from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import app
from backend.app.models import Category, Product

# A throw-away in-memory SQLite database: fast, and no PostgreSQL needed for tests.
test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

@pytest.fixture()
def db():
    Base.metadata.create_all(bind=test_engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
 
 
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
    db.add(Product(sku="MOUSE-001", name="Mouse", price=Decimal("799"), category=cat))
    db.commit()
    db.add(Product(sku="MOUSE-001", name="Another mouse", price=Decimal("899"), category=cat))
    with pytest.raises(IntegrityError):
        db.commit()


def test_product_price_must_be_positive(db):
    cat = Category(name="Electronics", slug="electronics")
    db.add(Product(sku="FREE-001", name="Free item", price=Decimal("0"), category=cat))
    with pytest.raises(IntegrityError):
        db.commit()
 