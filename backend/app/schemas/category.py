from pydantic import BaseModel, ConfigDict, Field

SLUG_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"   # lowercase words joined by "-": home-kitchen

class CategoryRead(BaseModel):
    """Category returned by the API, built directly from an ORM object."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    parent_id: int | None = None

class CategoryCreate(BaseModel):
    """POST /categories. parent_id empty = a top-level category."""

    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=120, pattern=SLUG_PATTERN)
    parent_id: int | None = Field(default=None, gt=0)

class CategoryMove(BaseModel):
    """PATCH /categories/{id}/parent. null = move to the top level."""

    parent_id: int | None = Field(gt=0)

class CategoryTree(BaseModel):
    """One node of the category tree. children holds the same type again (recursive model)."""

    id: int
    name: str
    slug: str
    children: list["CategoryTree"] = []