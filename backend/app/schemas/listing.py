"""Episode 045: the answer of GET /api/v1/products/facets — what the filter sidebar shows."""
from decimal import Decimal
 
from pydantic import BaseModel
 
from .home import BrandCount
 
 
class ProductFacets(BaseModel):
    brands: list[BrandCount]      # boAt (6), Philips (4) ... most products first
    min_price: Decimal | None     # cheapest and most expensive product for the price slider
    max_price: Decimal | None     # (None when nothing matches)