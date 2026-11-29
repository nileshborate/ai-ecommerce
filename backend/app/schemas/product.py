from pydantic import BaseModel, Field, model_validator

SKU_PATTERN = r"^[A-Z0-9-]+$"

class ProductCreate(BaseModel):
      sku: str = Field(min_length=3, max_length=30,  pattern=SKU_PATTERN)
      name: str = Field(min_length=1)
      price: float = Field(gt=0)
      category: str = Field(min_length=1)
      in_stock: bool

class Product(ProductCreate):
    id: int = Field(gt=0)
    
class ProductPatch(BaseModel):
      sku: str | None = Field(default=None, min_length=3, max_length=30, pattern=SKU_PATTERN)
      name: str | None = Field(default=None, min_length=1)
      price: float | None = Field(default=None, gt=0)
      category: str | None = Field(default=None, min_length=1)
      in_stock: bool | None = None

      @model_validator(mode="after")
      def nonempty_nonnull_patch(self):
          if not self.model_fields_set:
              raise ValueError("Send at least one field to update")
          for field_name in self.model_fields_set:
              if getattr(self, field_name) is None:
                  raise ValueError(f"{field_name} cannot be null")
          return self