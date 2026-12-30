"""Episode 048: the answers of the search endpoints (suggestions while typing + help when nothing is found)."""
from decimal import Decimal
 
from pydantic import BaseModel
 
from .product import ProductRead
 
 
class ProductSuggestion(BaseModel):
    """A SMALL product for the suggestion list: only what one row of the dropdown shows."""
 
    id: int
    name: str
    slug: str                    # the link is /p/{slug}-{id}
    brand: str | None = None
    price: Decimal
    image_url: str | None = None
 
 
class CategorySuggestion(BaseModel):
    name: str
    slug: str                    # the link is /c/{slug}
 
 
class SearchSuggestions(BaseModel):
    """GET /search/suggestions?q=boa → three short lists, shown as three groups in the dropdown."""
 
    query: str
    products: list[ProductSuggestion]
    categories: list[CategorySuggestion]
    brands: list[str]
 
 
class PopularCategory(CategorySuggestion):
    product_count: int
 
 
class SearchHelp(BaseModel):
    """GET /search/help: what the "no results" page shows instead of an empty screen."""
 
    categories: list[PopularCategory]
    products: list[ProductRead]