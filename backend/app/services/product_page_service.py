"""Episode 046: offers and the delivery estimate for the product details page.
 
The RULES live here, on the server: the browser only shows the answer.
A shopper can change JavaScript in DevTools, but not this code.
Episode 125 replaces the pincode rules below with a real serviceable_pincodes table.
"""
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_DOWN, Decimal
from sqlalchemy.orm import Session
 
from ..models import Product
from ..repositories import product_repository as repo
from ..schemas.product_page import DeliveryEstimate, Offer, OfferKind
 
IST = timezone(timedelta(hours=5, minutes=30))   # India has no daylight saving: a fixed offset is enough
 
FREE_DELIVERY_FROM = Decimal("499")
DELIVERY_FEE = Decimal("40")
BANK_PERCENT = Decimal("10")
BANK_MIN_ORDER = Decimal("1000")
BANK_MAX_SAVING = Decimal("1000")
EMI_FROM = Decimal("3000")
COD_LIMIT = Decimal("10000")
 
# First three digits of the pincode → (city, working days). Our warehouse is in Pune.
HUBS = {
    "411": ("Pune", 1), "412": ("Pune", 1),
    "400": ("Mumbai", 2), "401": ("Mumbai", 2),
    "110": ("Delhi", 4), "560": ("Bengaluru", 3),
}
SAME_REGION_DAYS = 3   # rest of Maharashtra / Gujarat / Goa (pincodes 3xxxxx and 4xxxxx)
FAR_DAYS = 5           # rest of India
 
 
def today() -> date:
    """Today in India. A function, so a test can replace it with a fixed date."""
    return datetime.now(IST).date()
 
 
def add_working_days(start: date, days: int) -> date:
    """start + N days, skipping Sundays (no deliveries on Sunday)."""
    current = start
    while days > 0:
        current += timedelta(days=1)
        if current.weekday() != 6:   # Monday = 0 ... Sunday = 6
            days -= 1
    return current
 
 
def _rupees(amount: Decimal) -> str:
    return f"₹{amount:,.0f}"
 
 
def get_offers(product: Product) -> list[Offer]:
    """Which store offers apply to THIS product, and how much each one saves."""
    offers: list[Offer] = []
    if product.price >= BANK_MIN_ORDER:
        saving = min(product.price * BANK_PERCENT / 100, BANK_MAX_SAVING).quantize(Decimal("1"), ROUND_DOWN)
        offers.append(Offer(kind=OfferKind.bank, title="Bank offer",
                            detail=f"{BANK_PERCENT:.0f}% instant discount on select bank cards, "
                                   f"up to {_rupees(BANK_MAX_SAVING)}",
                            you_save=saving))
    if product.price >= EMI_FROM:
        offers.append(Offer(kind=OfferKind.emi, title="No cost EMI",
                            detail="Pay in 3 or 6 monthly instalments, no extra interest"))
    if product.price >= FREE_DELIVERY_FROM:
        offers.append(Offer(kind=OfferKind.delivery, title="Free delivery",
                            detail="This product ships free", you_save=DELIVERY_FEE))
    else:
        offers.append(Offer(kind=OfferKind.delivery, title="Delivery",
                            detail=f"Free delivery on orders above {_rupees(FREE_DELIVERY_FROM)}"))
    return offers
 
 
def check_delivery(product: Product, pincode: str) -> DeliveryEstimate:
    """Can we deliver this product to this pincode, and when? (pincode already validated by the router)"""
    if product.stock <= 0:
        return DeliveryEstimate(pincode=pincode, deliverable=False,
                                message="Out of stock: we cannot deliver this product right now")
    if pincode.startswith("9"):   # 9xxxxx = Army Post Office pincodes
        return DeliveryEstimate(pincode=pincode, deliverable=False,
                                message="Sorry, we do not deliver to this pincode yet")
 
    city, days = HUBS.get(pincode[:3], (None, SAME_REGION_DAYS if pincode[0] in "34" else FAR_DAYS))
    when = add_working_days(today(), days)
    fee = Decimal("0") if product.price >= FREE_DELIVERY_FROM else DELIVERY_FEE
    return DeliveryEstimate(
        pincode=pincode, deliverable=True, city=city, days=days, delivery_date=when,
        delivery_fee=fee, cod_available=product.price <= COD_LIMIT,
        message=f"Delivery by {when:%a, %d %b}" + (" · Free" if fee == 0 else f" · {_rupees(fee)} delivery fee"),
    )

def similar_products(db: Session, product: Product, limit: int) -> list[Product]:
    """Episode 047: products like this one (same category, close price)."""
    return repo.similar(db, product, limit)