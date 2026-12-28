"""Episode 046: product details page — slug, offers and the delivery pincode check."""
from datetime import date
from decimal import Decimal
 
import pytest
 
from backend.app.models import Category, Product
from backend.app.schemas.product import make_slug
from backend.app.services import product_page_service
 
MONDAY = date(2026, 12, 28)   # a fixed "today", so the delivery dates never change
 
 
@pytest.fixture()
def shop(db, monkeypatch):
    monkeypatch.setattr(product_page_service, "today", lambda: MONDAY)
    cat = Category(name="Electronics", slug="electronics")
    db.add(cat)
    db.commit()
 
    def product(sku, name, price, stock=5):
        return Product(sku=sku, name=name, brand="Boat", price=Decimal(price),
                       mrp=Decimal(price) * 2, stock=stock, category_id=cat.id)
 
    items = {
        "earbuds": product("EAR-1", "Boat Airdopes 141", "1500"),
        "pen": product("PEN-1", "Gel Pen Pack", "149"),
        "tv": product("TV-1", "Smart TV 43-inch", "25000"),
        "gone": product("OUT-1", "Old Speaker", "999", stock=0),
    }
    db.add_all(items.values())
    db.commit()
    return {key: p.id for key, p in items.items()}
 
 
@pytest.mark.parametrize("name, slug", [
    ("Boat Airdopes 141", "boat-airdopes-141"),
    ("Levi's Denim Jeans", "levis-denim-jeans"),
    ("  USB-C Hub (7 in 1)!  ", "usb-c-hub-7-in-1"),
    ("Café Crème", "cafe-creme"),
    ("!!!", "product"),
])
def test_make_slug(name, slug):
    assert make_slug(name) == slug
 
 
def test_product_has_a_slug(client, shop):
    body = client.get(f"/products/{shop['earbuds']}").json()
    assert body["slug"] == "boat-airdopes-141"
 
 
def test_offers_for_a_1500_product(client, shop):
    offers = client.get(f"/products/{shop['earbuds']}/offers").json()
    kinds = [o["kind"] for o in offers]
    assert kinds == ["bank", "delivery"]                 # no EMI below ₹3,000
    assert offers[0]["you_save"] == "150"                # 10% of 1500
    assert offers[1]["title"] == "Free delivery"
 
 
def test_bank_saving_has_a_maximum(client, shop):
    offers = client.get(f"/products/{shop['tv']}/offers").json()
    assert [o["kind"] for o in offers] == ["bank", "emi", "delivery"]
    assert offers[0]["you_save"] == "1000"               # 10% of 25000 = 2500, capped at 1000
 
 
def test_cheap_product_has_no_bank_offer(client, shop):
    offers = client.get(f"/products/{shop['pen']}/offers").json()
    assert [o["kind"] for o in offers] == ["delivery"]
    assert "above ₹499" in offers[0]["detail"]
 
 
def test_delivery_in_pune_is_next_day(client, shop):
    body = client.get(f"/products/{shop['earbuds']}/delivery", params={"pincode": "411039"}).json()
    assert body["deliverable"] is True
    assert body["city"] == "Pune"
    assert body["days"] == 1
    assert body["delivery_date"] == "2026-12-29"         # Monday + 1 = Tuesday
    assert body["delivery_fee"] == "0"
    assert body["cod_available"] is True
 
 
def test_sunday_is_skipped(client, shop):
    # rest of India = 5 working days: Tue Wed Thu Fri Sat, (Sunday skipped), Monday
    body = client.get(f"/products/{shop['earbuds']}/delivery", params={"pincode": "700001"}).json()
    assert body["days"] == 5
    assert body["delivery_date"] == "2027-01-02"   # Tue 29, Wed 30, Thu 31, Fri 1, Sat 2
 
 
def test_add_working_days_skips_sunday():
    saturday = date(2027, 1, 2)
    assert product_page_service.add_working_days(saturday, 1) == date(2027, 1, 4)   # Monday
 
 
def test_cheap_product_pays_delivery_fee(client, shop):
    body = client.get(f"/products/{shop['pen']}/delivery", params={"pincode": "400001"}).json()
    assert body["city"] == "Mumbai"
    assert body["delivery_fee"] == "40"
    assert "₹40 delivery fee" in body["message"]
 
 
def test_no_cash_on_delivery_above_limit(client, shop):
    body = client.get(f"/products/{shop['tv']}/delivery", params={"pincode": "411001"}).json()
    assert body["deliverable"] is True
    assert body["cod_available"] is False
 
 
def test_army_post_office_not_deliverable(client, shop):
    body = client.get(f"/products/{shop['earbuds']}/delivery", params={"pincode": "900001"}).json()
    assert body["deliverable"] is False
    assert body["delivery_date"] is None
 
 
def test_out_of_stock_not_deliverable(client, shop):
    body = client.get(f"/products/{shop['gone']}/delivery", params={"pincode": "411039"}).json()
    assert body["deliverable"] is False
    assert "Out of stock" in body["message"]
 
 
@pytest.mark.parametrize("bad", ["41103", "4110390", "011039", "41a039", ""])
def test_bad_pincode_is_rejected(client, shop, bad):
    r = client.get(f"/products/{shop['earbuds']}/delivery", params={"pincode": bad})
    assert r.status_code == 422
 
 
def test_unknown_product_is_404(client, shop):
    assert client.get("/products/999/offers").status_code == 404
    assert client.get("/products/999/delivery", params={"pincode": "411039"}).status_code == 404
 