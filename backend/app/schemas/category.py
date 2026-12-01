from pydantic import BaseModel, ConfigDict
 
 
class CategoryRead(BaseModel):
    """Category returned by the API, built directly from an ORM object."""
 
    model_config = ConfigDict(from_attributes=True)
 
    id: int
    name: str
    slug: str