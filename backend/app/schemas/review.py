"""Episode 049: what the review endpoints accept and return."""
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal
 
from pydantic import BaseModel, Field, StringConstraints
 
Stars = Annotated[int, Field(ge=1, le=5, description="Whole stars, 1 to 5")]
# strip_whitespace: "   " is NOT a title. The lengths are checked after stripping.
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=100)]
Body = Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=2000)]
 
 
class ReviewCreate(BaseModel):
    rating: Stars
    title: Title
    body: Body
 
 
class ReviewUpdate(BaseModel):
    """Change your own review. Only the fields you send change."""
 
    rating: Stars | None = None
    title: Title | None = None
    body: Body | None = None
 
class ReviewPhotoPublic(BaseModel):
    """Episode 050: what SHOPPERS see of a photo (only approved ones are ever sent)."""
 
    id: int
    url: str
    width: int
    height: int
    
class ReviewRead(BaseModel):
    id: int
    product_id: int
    rating: int
    title: str
    body: str
    author: str                  # "Nilesh B." — never the email address
    is_verified_purchase: bool
    helpful_count: int
    photos: list[ReviewPhotoPublic] = []   # Episode 050: approved photos only
    created_at: datetime
    updated_at: datetime
 
 
class ReviewSort(StrEnum):
    recent = "recent"            # newest first (default)
    helpful = "helpful"          # most "helpful" votes first
    highest = "highest"          # 5 stars first
    lowest = "lowest"            # 1 star first
 
 
class StarCount(BaseModel):
    stars: int                   # 5, 4, 3, 2, 1
    count: int
 
 
class ReviewSummary(BaseModel):
    """The block on top: 4.3 ★, 120 ratings, and one bar per star."""
 
    product_id: int
    average: Decimal
    count: int
    breakdown: list[StarCount]   # always 5 rows, 5 → 1, zeros included (the bars need them)
 
 
class HelpfulVote(BaseModel):
    review_id: int
    helpful_count: int
    voted: bool

# ---------- Episode 050: review photos ----------
class ReviewPhotoRead(ReviewPhotoPublic):
    """What the AUTHOR (and admins) see: also the status and the file details."""
 
    review_id: int
    status: str
    content_type: str
    size_bytes: int
    created_at: datetime
 
 
class GalleryPhoto(ReviewPhotoPublic):
    """One photo in the "Customer photos" strip on the product page."""
 
    review_id: int
    rating: int
    author: str
 
 
class PhotoModeration(BaseModel):
    status: Literal["approved", "rejected"]