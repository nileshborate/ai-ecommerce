"""Episode 046: what the product details page asks the server besides the product itself."""
from datetime import date
from decimal import Decimal
from enum import Enum
 
from pydantic import BaseModel
 
 
class OfferKind(str, Enum):
    bank = "bank"
    emi = "emi"
    delivery = "delivery"
 
 
class Offer(BaseModel):
    kind: OfferKind
    title: str                    # "Bank offer"
    detail: str                   # "10% instant discount on select bank cards, up to ₹1,000"
    you_save: Decimal | None = None   # for THIS product, when we can calculate it
 
 
class DeliveryEstimate(BaseModel):
    """GET /products/{id}/delivery?pincode=411039 — can we deliver it there, and when?"""
 
    pincode: str
    deliverable: bool
    city: str | None = None             # known delivery hubs only ("Pune")
    days: int | None = None             # working days, Sundays not counted
    delivery_date: date | None = None   # the date, so the browser does not calculate it
    delivery_fee: Decimal = Decimal("0")
    cod_available: bool = False         # cash on delivery
    message: str                        # one sentence the page shows as it is