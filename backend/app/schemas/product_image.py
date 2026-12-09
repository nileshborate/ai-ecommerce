from pydantic import BaseModel, ConfigDict, Field, HttpUrl
 
 
class ProductImageCreate(BaseModel):
    """POST /products/{id}/images. Only a link: the file itself lives on a storage service."""
 
    url: HttpUrl = Field(description="Public image URL, e.g. https://cdn.example.com/mouse.jpg")
    alt_text: str | None = Field(default=None, max_length=200, description="Text for screen readers and SEO")
    is_main: bool = False

class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
 
    id: int
    url: str
    alt_text: str | None
    position: int
    is_main: bool