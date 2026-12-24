"""Episode 043: GET /api/v1/home — the homepage sections."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
 
import pytest
 
from backend.app.models import Category, Product
from backend.app.services.home_service import STORE_TZ, deals_end
 
URL = "/home"   # the test client already starts at /api/v1
 
 
@pytest.fixture()
def shop(db):
    cat = Category(name="Electronics", slug="electronics")
    db.add(cat)
    db.commit()
 
    def product(sku, price, mrp, *, brand="Philips", stock=5, reviews=0, active=True, age_days=0):
        return Product(sku=sku, name=sku.title(), brand=brand, price=Decimal(price), mrp=Decimal(mrp), stock=stock,
                       rating_count=reviews, is_active=active, category_id=cat.id,
                       created_at=datetime(2026, 12, 1, tzinfo=timezone.utc) - timedelta(days=age_days))
 
    db.add_all([
        product("HALF-OFF", "500", "1000", reviews=10, age_days=3),            # 50% off
        product("TEN-OFF", "900", "1000", brand="Boat", reviews=500, age_days=1),  # 10% off, most reviews
        product("NO-DEAL", "1000", "1000", brand="Boat", reviews=50, age_days=0),  # newest, no discount
        product("SOLD-OUT", "100", "1000", stock=0, reviews=900),               # 90% off but out of stock
        product("HIDDEN", "100", "1000", active=False, reviews=999),            # inactive
        product("NO-BRAND", "800", "1000", brand=None, age_days=2),             # 20% off, no brand
    ])
    db.commit()
 
 
def skus(rows):
    return [p["sku"] for p in rows]
 
 
def test_home_has_all_sections(client, shop):
    body = client.get(URL).json()
    assert set(body) == {"server_time", "deals", "best_sellers", "new_arrivals", "top_brands"}
 
 
def test_deals_biggest_discount_first_and_buyable_only(client, shop):
    deals = client.get(URL).json()["deals"]["items"]
    assert skus(deals) == ["HALF-OFF", "NO-BRAND", "TEN-OFF"]   # no sold-out, inactive or full-price products
    assert deals[0]["discount_percent"] == 50
 
 
def test_best_sellers_by_reviews_in_stock_only(client, shop):
    assert skus(client.get(URL).json()["best_sellers"])[:2] == ["TEN-OFF", "NO-DEAL"]
 
 
def test_new_arrivals_newest_first(client, shop):
    assert skus(client.get(URL).json()["new_arrivals"]) == ["NO-DEAL", "TEN-OFF", "NO-BRAND", "HALF-OFF"]
 
 
def test_top_brands_counted_and_sorted(client, shop):
    brands = client.get(URL).json()["top_brands"]
    # Philips: HALF-OFF + SOLD-OUT (inactive HIDDEN not counted); Boat: 2; same count → alphabetical
    assert brands == [{"name": "Boat", "product_count": 2}, {"name": "Philips", "product_count": 2}]
 
 
def test_deals_end_at_next_midnight_ist():
    now = datetime(2026, 12, 22, 20, 0, tzinfo=timezone.utc)   # = 23 Dec 01:30 in India
    end = deals_end(now)
    assert end == datetime(2026, 12, 24, 0, 0, tzinfo=STORE_TZ)
    assert end > now
 
 
def test_ends_at_is_in_the_future(client, shop):
    body = client.get(URL).json()
    server = datetime.fromisoformat(body["server_time"])
    ends = datetime.fromisoformat(body["deals"]["ends_at"])
    assert timedelta(0) < ends - server <= timedelta(days=1)
 
 
def test_empty_shop_returns_empty_rows(client):
    body = client.get(URL).json()
    assert body["deals"]["items"] == [] and body["best_sellers"] == [] and body["top_brands"] == []