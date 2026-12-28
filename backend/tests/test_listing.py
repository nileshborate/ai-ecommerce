"""Episode 045: listing page filters — several brands, minimum discount, and the facets endpoint."""
from decimal import Decimal
 
import pytest
 
from backend.app.models import Category, Product
 
URL = "/products"   # the test client already starts at /api/v1
 
 
@pytest.fixture()
def shop(db):
    audio = Category(name="Audio", slug="audio")
    books = Category(name="Books", slug="books")
    db.add_all([audio, books])
    db.commit()
 
    def product(sku, price, mrp, brand, cat, *, active=True):
        return Product(sku=sku, name=sku.title(), brand=brand, price=Decimal(price), mrp=Decimal(mrp),
                       stock=5, is_active=active, category_id=cat.id)
 
    db.add_all([
        product("BOAT-HALF", "500", "1000", "Boat", audio),        # 50% off
        product("BOAT-TEN", "900", "1000", "Boat", audio),         # 10% off
        product("SONY-QUARTER", "750", "1000", "Sony", audio),     # 25% off
        product("JBL-FULL", "2000", "2000", "JBL", audio),         # no discount
        product("JBL-HIDDEN", "100", "1000", "JBL", audio, active=False),
        product("BOOK", "300", "400", "Penguin", books),           # other category
    ])
    db.commit()
 
 
def skus(response):
    return sorted(p["sku"] for p in response.json()["items"])
 
 
def test_one_brand_still_works(client, shop):
    assert skus(client.get(URL, params={"brand": "boat"})) == ["BOAT-HALF", "BOAT-TEN"]   # case does not matter
 
 
def test_several_brands_are_or(client, shop):
    r = client.get(URL, params=[("brand", "Boat"), ("brand", "Sony")])
    assert skus(r) == ["BOAT-HALF", "BOAT-TEN", "SONY-QUARTER"]
 
 
def test_min_discount(client, shop):
    assert skus(client.get(URL, params={"min_discount": 25})) == ["BOAT-HALF", "BOOK", "SONY-QUARTER"]   # 25% counts
 
 
@pytest.mark.parametrize("bad", [-1, 96, "abc"])
def test_min_discount_validated(client, shop, bad):
    assert client.get(URL, params={"min_discount": bad}).status_code == 422
 
 
def test_facets_count_brands_without_the_brand_filter(client, shop):
    body = client.get(f"{URL}/facets", params={"category": "audio", "brand": "Sony"}).json()
    # ticking Sony must not hide the other brands: counts ignore the brand filter, the inactive JBL is not counted
    assert body["brands"] == [
        {"name": "Boat", "product_count": 2},
        {"name": "JBL", "product_count": 1},
        {"name": "Sony", "product_count": 1},
    ]
 
 
def test_facets_price_range_ignores_the_price_filter(client, shop):
    body = client.get(f"{URL}/facets", params={"category": "audio", "min_price": 800}).json()
    assert (body["min_price"], body["max_price"]) == ("500.00", "2000.00")
 
 
def test_facets_follow_other_filters(client, shop):
    body = client.get(f"{URL}/facets", params={"category": "audio", "min_discount": 20}).json()
    assert [b["name"] for b in body["brands"]] == ["Boat", "Sony"]
    assert (body["min_price"], body["max_price"]) == ("500.00", "750.00")
 
 
def test_facets_empty_when_nothing_matches(client, shop):
    body = client.get(f"{URL}/facets", params={"q": "nothing-like-this"}).json()
    assert body == {"brands": [], "min_price": None, "max_price": None}
 
 
def test_facets_route_is_not_taken_as_a_product_id(client, shop):
    assert client.get(f"{URL}/facets").status_code == 200