from typing import Annotated
 
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..schemas.product import ProductRead
from ..schemas.product_page import DeliveryEstimate, Offer
from ..services import product_page_service, product_service
 
# Episode 046: extra information for the product details page, UNDER the product: /products/5/offers
router = APIRouter(prefix="/products/{product_id}", tags=["Product page"])
 
# 6 digits, the first one is never 0. The browser checks this too, but the server must check again:
# anybody can call the API directly (Swagger, curl, a script).
PINCODE = r"^[1-9][0-9]{5}$"
 
 
@router.get("/offers", response_model=list[Offer])
def product_offers(product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Store offers for this product (bank offer, EMI, free delivery) with how much each saves."""
    return product_page_service.get_offers(product_service.get_product(db, product_id))
 
 
@router.get("/delivery", response_model=DeliveryEstimate)
def product_delivery(
    pincode: Annotated[str, Query(pattern=PINCODE, description="6-digit Indian pincode, e.g. 411039")],
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    """Can we deliver this product to this pincode, and by which date?"""
    return product_page_service.check_delivery(product_service.get_product(db, product_id), pincode)

@router.get("/similar", response_model=list[ProductRead])
def product_similar(
    product_id: int = Path(gt=0),
    limit: int = Query(default=8, ge=1, le=12),
    db: Session = Depends(get_db),
):
    """Episode 047: Similar Products — same category, closest price first, never the product itself."""
    product = product_service.get_product(db, product_id)
    return product_page_service.similar_products(db, product, limit)