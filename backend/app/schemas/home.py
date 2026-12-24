"""Episode 043: the answer of GET /api/v1/home — everything the homepage needs in ONE request."""
from datetime import datetime
 
from pydantic import BaseModel
 
from .product import ProductRead
 
 
class Deals(BaseModel):
    """Deals of the Day + when they end. The END time comes from the server, never the browser."""
 
    ends_at: datetime
    items: list[ProductRead]
 
 
class BrandCount(BaseModel):
    name: str
    product_count: int
 
 
class HomeRead(BaseModel):
    # The server's own clock: the browser uses it to correct a wrong computer clock.
    server_time: datetime
    deals: Deals
    best_sellers: list[ProductRead]
    new_arrivals: list[ProductRead]
    top_brands: list[BrandCount]