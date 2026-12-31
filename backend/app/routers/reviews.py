from typing import Annotated
 
from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session
 
from ..core.deps import get_current_user
from ..db.session import get_db
from ..models import User
from ..schemas.common import Page
from ..schemas.review import HelpfulVote, ReviewCreate, ReviewRead, ReviewSort, ReviewSummary, ReviewUpdate
from ..services import review_service
 
# Episode 049: ratings & reviews.
# Reading is public. Writing and voting need a login (Authorize in Swagger; the login page comes in EP052).
router = APIRouter(tags=["Reviews"])
 
CurrentUser = Annotated[User, Depends(get_current_user)]
LOGIN_NEEDED = {401: {"description": "Not logged in"}}
 
 
@router.get("/products/{product_id}/reviews", response_model=Page[ReviewRead])
def list_reviews(
    product_id: int = Path(gt=0),
    sort: ReviewSort = ReviewSort.recent,
    rating: Annotated[int | None, Query(ge=1, le=5, description="Only reviews with this many stars")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=20)] = 5,
    db: Session = Depends(get_db),
):
    """One page of reviews: newest, most helpful, highest or lowest first."""
    return review_service.list_reviews(db, product_id, sort, rating, page, size)
 
 
@router.get("/products/{product_id}/reviews/summary", response_model=ReviewSummary)
def review_summary(product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """The average, the number of ratings, and how many reviews per star (for the bars)."""
    return review_service.get_summary(db, product_id)
 
 
@router.post("/products/{product_id}/reviews", response_model=ReviewRead,
             status_code=status.HTTP_201_CREATED, responses={**LOGIN_NEEDED, 409: {"description": "Already reviewed"}})
def create_review(payload: ReviewCreate, user: CurrentUser, product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Write a review: 1–5 stars, a title and a text. One review per customer per product."""
    return review_service.create_review(db, product_id, payload, user)
 
 
@router.patch("/reviews/{review_id}", response_model=ReviewRead, responses=LOGIN_NEEDED)
def update_review(payload: ReviewUpdate, user: CurrentUser, review_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Change your own review."""
    return review_service.update_review(db, review_id, payload, user)
 
 
@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT, responses=LOGIN_NEEDED)
def delete_review(user: CurrentUser, review_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Delete your own review (an admin may delete any review)."""
    review_service.delete_review(db, review_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
 
 
@router.put("/reviews/{review_id}/helpful", response_model=HelpfulVote, responses=LOGIN_NEEDED)
def vote_helpful(user: CurrentUser, review_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """ "This review was helpful". PUT = safe to repeat: still one vote."""
    return review_service.vote_helpful(db, review_id, user)
 
 
@router.delete("/reviews/{review_id}/helpful", response_model=HelpfulVote, responses=LOGIN_NEEDED)
def remove_helpful(user: CurrentUser, review_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Take your vote back."""
    return review_service.remove_helpful(db, review_id, user)