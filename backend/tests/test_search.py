"""Episode 048: search suggestions, multi-word search, LIKE escaping and the "no results" help."""
from decimal import Decimal
 
import pytest
 
from backend.app.models import Category, Product
 
 
@pytest.fixture()
def catalog(db):
    audio = Category(name="Audio", slug="audio")
    cables = Category(name="Cables", slug="cables")
    fitness = Category(name="Fitness", slug="fitness")
    db.add_all([audio, cables, fitness])
    db.commit()
 
    def product(sku, name, brand, category, rating="4.0", count=10, stock=5, active=True):
        return Product(sku=sku, name=name, brand=brand, price=Decimal("999"), mrp=Decimal("1999"),
                       rating=Decimal(rating), rating_count=count, stock=stock, is_active=active,
                       category_id=category.id)
 
    db.add_all([
        product("EAR-1", "Airdopes 141 Earbuds", "boAt", audio, rating="4.5"),
        product("EAR-2", "Boat Rockerz 450 Headphones", "boAt", audio, rating="4.1"),
        product("EAR-3", "Buds 2 Earbuds", "OnePlus", audio, rating="4.8"),
        product("EAR-4", "Old Earbuds", "boAt", audio, active=False),          # never suggested
        product("CAB-1", "USB_C Cable 1m", "Portronics", cables),
        product("CAB-2", "USB C Cable 2m", "Portronics", cables),
        product("CAB-3", "100% Copper Cable", "Generic", cables),
        product("FIT-1", "Yoga Mat", "Boldfit", fitness, count=500),
    ])
    db.commit()
 
 
def names(response):
    assert response.status_code == 200, response.text
    return [p["name"] for p in response.json()["products"]]
 
 
# ---------- suggestions ----------
def test_suggestions_has_products_categories_and_brands(client, catalog):
    body = client.get("/search/suggestions?q=boa").json()
    assert body["query"] == "boa"
    assert body["brands"] == ["boAt"]               # case does not matter: boa → boAt
    assert body["categories"] == []
    # "Boat Rockerz" STARTS with "boa" → first; then by rating. The inactive product never shows.
    assert [p["name"] for p in body["products"]] == ["Boat Rockerz 450 Headphones", "Airdopes 141 Earbuds"]
 
 
def test_suggestion_has_slug_for_the_link(client, catalog):
    first = client.get("/search/suggestions?q=yoga").json()["products"][0]
    assert first["slug"] == "yoga-mat"
    assert set(first) == {"id", "name", "slug", "brand", "price", "image_url"}   # small: only what a row shows
 
 
def test_suggestions_find_categories(client, catalog):
    body = client.get("/search/suggestions?q=aud").json()
    assert body["categories"] == [{"name": "Audio", "slug": "audio"}]
 
 
def test_suggestions_limit(client, catalog):
    assert len(names(client.get("/search/suggestions?q=earbuds&limit=1"))) == 1
    assert client.get("/search/suggestions?q=earbuds&limit=11").status_code == 422
    assert client.get("/search/suggestions?q=earbuds&limit=0").status_code == 422
 
 
@pytest.mark.parametrize("q", ["", "a", "x" * 51])
def test_suggestions_query_length(client, catalog, q):
    assert client.get(f"/search/suggestions?q={q}").status_code == 422
 
 
def test_suggestions_extra_spaces(client, catalog):
    body = client.get("/search/suggestions", params={"q": "  boat   rockerz  "}).json()
    assert body["query"] == "boat rockerz"
    assert [p["name"] for p in body["products"]] == ["Boat Rockerz 450 Headphones"]
 
 
def test_no_suggestions_is_empty_lists_not_an_error(client, catalog):
    body = client.get("/search/suggestions?q=earbudz").json()
    assert body == {"query": "earbudz", "products": [], "categories": [], "brands": []}
 
 
# ---------- every word, name OR brand ----------
def test_all_words_must_match_name_or_brand(client, catalog):
    found = names(client.get("/search/suggestions?q=boat earbuds"))
    assert found == ["Airdopes 141 Earbuds"]        # "boat" is the BRAND, "earbuds" is in the NAME
 
 
def test_product_list_search_uses_words_and_brand(client, catalog):
    body = client.get("/products", params={"q": "oneplus buds"}).json()
    assert [p["sku"] for p in body["items"]] == ["EAR-3"]
 
 
# ---------- LIKE wildcards are escaped ----------
def test_underscore_is_not_a_wildcard(client, catalog):
    # without escaping, "usb_c" would also match "USB C" (_ = any ONE character)
    assert names(client.get("/search/suggestions?q=usb_c")) == ["USB_C Cable 1m"]
 
 
def test_percent_is_not_a_wildcard(client, catalog):
    # without escaping, "100%" would mean "starts with 100 and then anything"
    assert names(client.get("/search/suggestions", params={"q": "0% c"})) == ["100% Copper Cable"]
 
 
# ---------- the "no results" help ----------
def test_search_help(client, catalog):
    body = client.get("/search/help").json()
    assert body["categories"][0] == {"name": "Audio", "slug": "audio", "product_count": 3}   # inactive not counted
    assert [c["slug"] for c in body["categories"]] == ["audio", "cables", "fitness"]
    assert body["products"][0]["sku"] == "FIT-1"     # most reviews = best seller
    assert len(body["products"]) <= 8