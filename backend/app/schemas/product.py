from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator
from .category import CategoryRead
SKU_PATTERN = r"^[A-Z0-9-]+$"

class ProductCreate(BaseModel):
    """Data the client sends to create (POST) or replace (PUT) a product."""
    sku: str = Field(min_length=3, max_length=30, pattern=SKU_PATTERN)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    brand: str | None = Field(default=None, max_length=80)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    is_active: bool = True
    category_id: int = Field(gt=0)
    
class ProductPatch(BaseModel):
    """PATCH: send only the fields you want to change."""
    sku: str | None = Field(default=None, min_length=3, max_length=30, pattern=SKU_PATTERN)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    brand: str | None = Field(default=None, max_length=80)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)
    is_active: bool | None = None
    category_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def nonempty_nonnull_patch(self):
        if not self.model_fields_set:
            raise ValueError("Send at least one field to update")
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
    stock: int
    is_active: bool
    category: CategoryRead
    created_at: datetime
    updated_at: datetime
 
    @computed_field
    @property
    def in_stock(self) -> bool:
        return self.stock > 0