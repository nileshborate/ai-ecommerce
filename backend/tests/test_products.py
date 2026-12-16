"""Product CRUD API tests on a real (SQLite) database."""
from decimal import Decimal

import pytest

from backend.app.models import Category, Product
from backend.app.services import product_service


# Episode 032: catalog writes need an admin, so in this file every request is
# sent as an admin. (A fixture can override another one with the same name.)
@pytest.fixture()
def client(client, admin_headers):
    client.headers.update(admin_headers)
    return client


@pytest.fixture()
def seed(db):
    """Two categories and three products, like our demo data."""
    electronics = Category(name="Electronics", slug="electronics")
    stationery = Category(name="Stationery", slug="stationery")
    db.add_all([electronics, stationery])
    db.commit()
    db.add_all([
        Product(sku="MOUSE-001", name="Wireless Mouse", price=Decimal("799"), mrp=Decimal("999"), stock=25, category_id=electronics.id),
        Product(sku="NOTE-001", name="Notebook", price=Decimal("149"), mrp=Decimal("149"), stock=100, category_id=stationery.id),
        Product(sku="CABLE-001", name="USB-C Cable", price=Decimal("399"), mrp=Decimal("399"), stock=0, category_id=electronics.id),
    ])
    db.commit()
    return {"electronics": electronics.id, "stationery": stationery.id}


def valid_product(category_id=1):
    return {
        "sku": "KB-001",
        "name": "Mechanical Keyboard",
        "brand": "Logitech",
        "price": "1999.00",
        "stock": 5,
        "category_id": category_id,
    }


# ---------- GET list: page, filters, sort (Episode 023) ----------
def skus(response):
    return [p["sku"] for p in response.json()["items"]]


def test_list_returns_a_page(client, seed):
    body = client.get("/products").json()
    assert (body["total"], body["page"], body["size"], body["pages"]) == (3, 1, 12, 1)
    assert len(body["items"]) == 3


def test_filter_by_category_and_stock(client, seed):
    response = client.get("/products?category=electronics&in_stock=true")
    assert skus(response) == ["MOUSE-001"]
    assert response.json()["total"] == 1


def test_pagination_pages_and_total(client, seed):
    first = client.get("/products?size=2&page=1&sort=price_asc").json()
    second = client.get("/products?size=2&page=2&sort=price_asc").json()
    assert (first["total"], first["pages"]) == (3, 2)
    assert [p["sku"] for p in first["items"]] == ["NOTE-001", "CABLE-001"]
    assert [p["sku"] for p in second["items"]] == ["MOUSE-001"]
    assert client.get("/products?size=2&page=3").json()["items"] == []


def test_sort_by_price(client, seed):
    assert skus(client.get("/products?sort=price_asc")) == ["NOTE-001", "CABLE-001", "MOUSE-001"]
    assert skus(client.get("/products?sort=price_desc")) == ["MOUSE-001", "CABLE-001", "NOTE-001"]


def test_price_range(client, seed):
    response = client.get("/products?min_price=300&max_price=800&sort=price_asc")
    assert skus(response) == ["CABLE-001", "MOUSE-001"]


def test_min_price_above_max_price_returns_422(client, seed):
    response = client.get("/products?min_price=2000&max_price=500")
    assert response.status_code == 422
    assert "min_price cannot be greater than max_price" in response.text


def test_brand_search_and_rating_filters(client, seed):
    client.patch("/products/1", json={"brand": "Logitech", "rating": "4.4", "rating_count": 120})
    assert skus(client.get("/products?brand=logitech")) == ["MOUSE-001"]
    assert skus(client.get("/products?q=mouse")) == ["MOUSE-001"]
    assert skus(client.get("/products?min_rating=4")) == ["MOUSE-001"]


def test_sort_by_discount_and_popularity(client, seed):
    client.patch("/products/2", json={"rating_count": 50})
    assert skus(client.get("/products?sort=discount"))[0] == "MOUSE-001"   # mrp 999, price 799 = 20%
    assert skus(client.get("/products?sort=popularity"))[0] == "NOTE-001"


def test_inactive_products_are_hidden(client, seed):
    client.patch("/products/3", json={"is_active": False})
    assert client.get("/products").json()["total"] == 2


def test_invalid_list_parameters_return_422(client, seed):
    for query in ["page=0", "size=0", "size=51", "sort=cheap", "min_rating=6", "q=a"]:
        assert client.get(f"/products?{query}").status_code == 422, query
    assert client.get("/products/abc").status_code == 422


def test_product_by_id_has_category_and_in_stock(client, seed):
    body = client.get("/products/2").json()
    assert body["sku"] == "NOTE-001"
    assert body["price"] == "149.00"
    assert body["category"] == {"id": seed["stationery"], "name": "Stationery", "slug": "stationery", "parent_id": None}
    assert body["in_stock"] is True


def test_missing_product_returns_404(client, seed):
    response = client.get("/products/999")
    assert response.status_code == 404
    assert response.json()["message"] == "Product not found"


# ---------- POST ----------
def test_create_product_saves_to_database(client, seed, db):
    response = client.post("/products", json=valid_product(seed["electronics"]))
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 4
    assert body["category"]["slug"] == "electronics"
    assert body["created_at"] is not None
    assert db.get(Product, 4).name == "Mechanical Keyboard"


def test_duplicate_sku_returns_409(client, seed):
    response = client.post("/products", json={**valid_product(), "sku": "MOUSE-001"})
    assert response.status_code == 409
    assert response.json()["message"] == "SKU already exists"


def test_unknown_category_returns_422(client, seed):
    response = client.post("/products", json=valid_product(category_id=99))
    assert response.status_code == 422
    assert response.json()["message"] == "Category does not exist"


def test_invalid_price_and_sku_return_422(client, seed):
    assert client.post("/products", json={**valid_product(), "price": "-10"}).status_code == 422
    assert client.post("/products", json={**valid_product(), "sku": "bad sku"}).status_code == 422


def test_integrity_error_rolls_back_and_returns_409(client, seed, db, monkeypatch):
    # Simulate two requests racing: our own SKU check passes, the UNIQUE constraint fails.
    monkeypatch.setattr(product_service, "_ensure_unique_sku", lambda *args, **kwargs: None)
    response = client.post("/products", json={**valid_product(), "sku": "MOUSE-001"})
    assert response.status_code == 409
    # After rollback the session still works.
    assert client.get("/products").status_code == 200
    assert client.get("/products").json()["total"] == 3


# ---------- PUT ----------
def test_put_replaces_entire_product(client, seed):
    response = client.put("/products/2", json=valid_product(seed["electronics"]))
    assert response.status_code == 200
    body = response.json()
    assert (body["id"], body["sku"], body["category"]["slug"]) == (2, "KB-001", "electronics")


def test_put_requires_all_fields(client, seed):
    assert client.put("/products/2", json={"name": "New Notebook"}).status_code == 422


def test_put_existing_sku_returns_409(client, seed):
    assert client.put("/products/2", json={**valid_product(), "sku": "MOUSE-001"}).status_code == 409


# ---------- PATCH ----------
def test_patch_only_one_field(client, seed):
    response = client.patch("/products/2", json={"price": "129.00"})
    assert response.status_code == 200
    assert response.json()["price"] == "129.00"
    assert response.json()["name"] == "Notebook"


def test_patch_stock_zero_sets_in_stock_false(client, seed):
    assert client.patch("/products/2", json={"stock": 0}).json()["in_stock"] is False


def test_patch_empty_or_null_returns_422(client, seed):
    assert client.patch("/products/2", json={}).status_code == 422
    assert client.patch("/products/2", json={"name": None}).status_code == 422


def test_patch_brand_can_be_cleared(client, seed):
    client.patch("/products/2", json={"brand": "Classmate"})
    assert client.patch("/products/2", json={"brand": None}).json()["brand"] is None


def test_patch_duplicate_sku_returns_409(client, seed):
    assert client.patch("/products/2", json={"sku": "MOUSE-001"}).status_code == 409


# ---------- DELETE ----------
def test_delete_returns_204_and_removes_row(client, seed, db):
    response = client.delete("/products/2")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/products/2").status_code == 404
    assert db.get(Product, 2) is None


def test_delete_missing_product_returns_404(client, seed):
    assert client.delete("/products/999").status_code == 404


# ---------- Episode 022: MRP, discount and rating ----------
def test_read_has_mrp_discount_and_rating(client, seed):
    body = client.get("/products/1").json()
    assert (body["price"], body["mrp"], body["savings"]) == ("799.00", "999.00", "200.00")
    assert body["discount_percent"] == 20
    assert (body["rating"], body["rating_count"]) == ("0.0", 0)


def test_create_without_mrp_uses_price(client, seed):
    body = client.post("/products", json=valid_product(seed["electronics"])).json()
    assert body["mrp"] == body["price"] == "1999.00"
    assert body["discount_percent"] == 0


def test_create_with_mrp_below_price_returns_422(client, seed):
    response = client.post("/products", json={**valid_product(), "mrp": "999.00"})
    assert response.status_code == 422
    assert "MRP cannot be less than the selling price" in response.text


def test_rating_must_be_between_0_and_5(client, seed):
    assert client.post("/products", json={**valid_product(), "rating": "5.5"}).status_code == 422
    assert client.patch("/products/1", json={"rating": "-1"}).status_code == 422
    body = client.patch("/products/1", json={"rating": "4.3", "rating_count": 128}).json()
    assert (body["rating"], body["rating_count"]) == ("4.3", 128)


def test_patch_mrp_below_current_price_returns_422(client, seed):
    response = client.patch("/products/1", json={"mrp": "500.00"})
    assert response.status_code == 422
    assert response.json()["message"] == "MRP cannot be less than the selling price"
    assert client.get("/products/1").json()["mrp"] == "999.00"  # nothing changed


def test_patch_price_updates_discount(client, seed):
    assert client.patch("/products/1", json={"price": "749.25"}).json()["discount_percent"] == 25


def test_database_check_blocks_mrp_below_price(db, seed):
    import pytest
    from sqlalchemy.exc import IntegrityError
    product = db.get(Product, 2)
    product.mrp = Decimal("10")   # bypass the API: the CHECK constraint still protects us
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
