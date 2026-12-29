"""Episode 047: product page part 2 — highlights, specifications, similar products, recently viewed."""
from decimal import Decimal
 
import pytest
 
from backend.app.models import Category, Product
 
 
@pytest.fixture()
def catalog(db):
    audio = Category(name="Audio", slug="audio")
    books = Category(name="Books", slug="books")
    db.add_all([audio, books])
    db.commit()
 
    def product(sku, price, category, stock=10, active=True, rating="4.0"):
        return Product(sku=sku, name=f"Product {sku}", price=Decimal(price), mrp=Decimal(price),
                       stock=stock, is_active=active, rating=Decimal(rating), category_id=category.id)
 
    items = {
        "main": product("EAR-1", "1500", audio),
        "close": product("EAR-2", "1600", audio),          # ₹100 away
        "far": product("EAR-3", "4000", audio),            # ₹2,500 away
        "cheap": product("EAR-4", "1300", audio),          # ₹200 away
        "empty": product("EAR-5", "1500", audio, stock=0),  # out of stock: never "similar"
        "hidden": product("EAR-6", "1500", audio, active=False),
        "book": product("BOOK-1", "1500", books),          # same price, other category
    }
    db.add_all(items.values())
    db.commit()
    return {key: p.id for key, p in items.items()}
 
 
def new_product(category_id, **extra):
    return {"sku": "SPEC-1", "name": "Boat Airdopes 141", "price": "1499", "category_id": category_id, **extra}
 
 
# ---------- highlights + specifications ----------
def test_create_with_highlights_and_specifications(admin_client, catalog, db):
    category_id = db.get(Product, catalog["main"]).category_id
    specs = [{"name": "Bluetooth", "value": "5.3"}, {"name": "Battery", "value": "40 hours"},
             {"name": "Area", "value": "Pune"}]                 # NOT in alphabetical order on purpose
    r = admin_client.post("/products", json=new_product(category_id, highlights=["IPX4", "Fast charge"],
                                                        specifications=specs))
    assert r.status_code == 201
    body = admin_client.get(f"/products/{r.json()['id']}").json()
    assert body["highlights"] == ["IPX4", "Fast charge"]
    assert body["specifications"] == specs                     # same order back (a list, not an object)
 
 
def test_old_products_have_empty_lists(client, catalog):
    body = client.get(f"/products/{catalog['main']}").json()
    assert body["highlights"] == [] and body["specifications"] == []
 
 
def test_patch_specifications(admin_client, catalog):
    r = admin_client.patch(f"/products/{catalog['main']}", json={"specifications": [{"name": "Colour", "value": "Black"}]})
    assert r.status_code == 200
    assert r.json()["specifications"] == [{"name": "Colour", "value": "Black"}]
 
 
@pytest.mark.parametrize("extra", [
    {"highlights": ["x"] * 9},                                                        # more than 8
    {"highlights": [""]},                                                             # empty text
    {"highlights": ["x" * 121]},                                                      # too long
    {"specifications": [{"name": "Weight", "value": "1 kg"}, {"name": "weight", "value": "2 kg"}]},  # twice
    {"specifications": [{"name": "Weight"}]},                                         # no value
    {"specifications": [{"name": "", "value": "1 kg"}]},
])
def test_bad_highlights_or_specifications(admin_client, catalog, db, extra):
    category_id = db.get(Product, catalog["main"]).category_id
    assert admin_client.post("/products", json=new_product(category_id, **extra)).status_code == 422
 
 
def test_patch_specifications_cannot_be_null(admin_client, catalog):
    assert admin_client.patch(f"/products/{catalog['main']}", json={"specifications": None}).status_code == 422
 
 
# ---------- similar products ----------
def test_similar_same_category_closest_price_first(client, catalog):
    body = client.get(f"/products/{catalog['main']}/similar").json()
    assert [p["id"] for p in body] == [catalog["close"], catalog["cheap"], catalog["far"]]
 
 
def test_similar_never_itself_hidden_empty_or_other_category(client, catalog):
    ids = {p["id"] for p in client.get(f"/products/{catalog['main']}/similar").json()}
    assert not ids & {catalog["main"], catalog["hidden"], catalog["empty"], catalog["book"]}
 
 
def test_similar_limit(client, catalog):
    assert len(client.get(f"/products/{catalog['main']}/similar", params={"limit": 2}).json()) == 2
    assert client.get(f"/products/{catalog['main']}/similar", params={"limit": 13}).status_code == 422
 
 
def test_similar_unknown_product(client, catalog):
    assert client.get("/products/999999/similar").status_code == 404
 
 
# ---------- recently viewed: by ids ----------
def test_by_ids_keeps_the_order(client, catalog):
    ids = [catalog["far"], catalog["main"], catalog["book"]]
    body = client.get("/products/by-ids", params={"ids": ids}).json()
    assert [p["id"] for p in body] == ids
 
 
def test_by_ids_skips_unknown_hidden_and_repeats(client, catalog):
    ids = [catalog["main"], 999999, catalog["hidden"], catalog["main"]]
    body = client.get("/products/by-ids", params={"ids": ids}).json()
    assert [p["id"] for p in body] == [catalog["main"]]
 
 
@pytest.mark.parametrize("params", [{}, {"ids": list(range(1, 22))}, {"ids": ["abc"]}])
def test_by_ids_bad_requests(client, catalog, params):
    assert client.get("/products/by-ids", params=params).status_code == 422