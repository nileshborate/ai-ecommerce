from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator
from .category import CategoryRead
from .product_image import ProductImageRead
from enum import Enum

import re
import unicodedata
from typing import Annotated

SKU_PATTERN = r"^[A-Z0-9-]+$"
DESCRIPTION_MAX = 5000   # Episode 037: about two pages of text, plenty for a product

def make_slug(text: str, max_length: int = 80) -> str:
    """Episode 046: "Levi's Denim Jeans" → "levis-denim-jeans" (the readable part of a product URL)."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()  # é → e
    text = text.lower().replace("'", "")                       # levi's → levis (not levi-s)
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")        # everything else → one dash
    return text[:max_length].rstrip("-") or "product"


HIGHLIGHTS_MAX = 8      # Episode 047: short bullet points at the top of the product page
SPECIFICATIONS_MAX = 40
Highlight = Annotated[str, Field(min_length=1, max_length=120)]

class ProductSpec(BaseModel):
    """Episode 047: one row of the specifications table: name = "Battery life", value = "Up to 40 hours"."""
    name: str = Field(min_length=1, max_length=60)
    value: str = Field(min_length=1, max_length=200)

def _unique_spec_names(specs: list[ProductSpec] | None) -> None:
    """Two rows called "Weight" would confuse the shopper: names must be unique (any upper/lower case)."""
    names = [s.name.strip().lower() for s in specs or []]
    if len(names) != len(set(names)):
        raise ValueError("Specification names must be unique")
    
class ProductCreate(BaseModel):
    """Data the client sends to create (POST) or replace (PUT) a product."""
    sku: str = Field(min_length=3, max_length=30, pattern=SKU_PATTERN)
    name: str = Field(min_length=1, max_length=200)
    # Episode 037: every text field needs a maximum, a description too.
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX)
    brand: str | None = Field(default=None, max_length=80)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    mrp: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2,
                                description="Maximum Retail Price. Empty = same as price (no discount)")
    rating: Decimal = Field(default=Decimal("0"), ge=0, le=5, max_digits=2, decimal_places=1)
    rating_count: int = Field(default=0, ge=0)
    stock: int = Field(default=0, ge=0)
    is_active: bool = True
    category_id: int = Field(gt=0)
     # Episode 047
    highlights: list[Highlight] = Field(default_factory=list, max_length=HIGHLIGHTS_MAX)
    specifications: list[ProductSpec] = Field(default_factory=list, max_length=SPECIFICATIONS_MAX)
    
    @model_validator(mode="after")
    def mrp_not_below_price(self):
        if self.mrp is None:
            self.mrp = self.price
        if self.mrp < self.price:
            raise ValueError("MRP cannot be less than the selling price")
        _unique_spec_names(self.specifications)   # Episode 047
        return self
    
class ProductPatch(BaseModel):
    """PATCH: send only the fields you want to change."""
    sku: str | None = Field(default=None, min_length=3, max_length=30, pattern=SKU_PATTERN)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX)
    brand: str | None = Field(default=None, max_length=80)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    mrp: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    rating: Decimal | None = Field(default=None, ge=0, le=5, max_digits=2, decimal_places=1)
    rating_count: int | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    is_active: bool | None = None
    category_id: int | None = Field(default=None, gt=0)
    highlights: list[Highlight] | None = Field(default=None, max_length=HIGHLIGHTS_MAX)   # Episode 047
    specifications: list[ProductSpec] | None = Field(default=None, max_length=SPECIFICATIONS_MAX)

    @model_validator(mode="after")
    def nonempty_nonnull_patch(self):
        if not self.model_fields_set:
            raise ValueError("Send at least one field to update")
        _unique_spec_names(self.specifications)   # Episode 047
        nullable = {"description", "brand"}
        for field_name in self.model_fields_set - nullable:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self

class ProductRead(BaseModel):
    """Product returned by the API, built directly from the ORM object."""
 
    model_config = ConfigDict(from_attributes=True)
 
    id: int
    sku: str
    name: str
    description: str | None
    brand: str | None
    price: Decimal
    mrp: Decimal  
    rating: Decimal  
    rating_count: int
    stock: int
    is_active: bool
    category: CategoryRead
    images: list[ProductImageRead] = []
    highlights: list[str] = []               # Episode 047
    specifications: list[ProductSpec] = []   # Episode 047
    created_at: datetime
    updated_at: datetime
 
    @computed_field
    @property
    def in_stock(self) -> bool:
        return self.stock > 0
    
    @computed_field
    @property
    def discount_percent(self) -> int:
        """(MRP - price) / MRP x 100, rounded. Calculated, never stored."""
        if self.mrp <= self.price:
            return 0
        percent = (self.mrp - self.price) * 100 / self.mrp
        return int(percent.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    @computed_field
    @property
    def savings(self) -> Decimal:
        """How much the customer saves: MRP - price."""
        return self.mrp - self.price
    
    @computed_field
    @property
    def slug(self) -> str:
        """Episode 046: made from the name, never stored. The URL is /p/{slug}-{id}."""
        return make_slug(self.name)
    
    @computed_field
    @property
    def main_image_url(self) -> str | None:
        """URL of the main image (the store's product card shows this one)."""
        return next((img.url for img in self.images if img.is_main), None)

class ProductSort(str, Enum):
    """Sort options for the product list (like a store's "Sort by" menu)."""

    newest = "newest"
    price_asc = "price_asc"
    price_desc = "price_desc"
    rating = "rating"
    popularity = "popularity"
    discount = "discount"

class ProductFilters(BaseModel):
    """Query parameters for GET /products, validated together."""

    page: int = Field(default=1, ge=1)
    size: int = Field(default=12, ge=1, le=50)
    category: str | None = Field(default=None, description="Category slug, e.g. electronics")
    # Episode 045: several brands at once → ?brand=Boat&brand=Philips (a list in the query string)
    brand: list[str] | None = Field(default=None, max_length=20, description="One or more brands")
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    min_rating: Decimal | None = Field(default=None, ge=0, le=5)
    in_stock: bool | None = None
    # Episode 045: "25% off or more" → ?min_discount=25
    min_discount: int | None = Field(default=None, ge=0, le=95, description="Minimum discount in percent")
    q: str | None = Field(default=None, min_length=2, max_length=50, description="Search words (all must be in the name or brand)")
    sort: ProductSort = ProductSort.newest
    
    @model_validator(mode="after")
    def price_range_valid(self):
        if self.min_price is not None and self.max_price is not None and self.min_price > self.max_price:
            raise ValueError("min_price cannot be greater than max_price")
        return self