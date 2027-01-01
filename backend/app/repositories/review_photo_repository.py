"""Episode 050: database access for review photos."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
 
from ..models import PhotoStatus, Review, ReviewPhoto
 
 
def get(db: Session, photo_id: int) -> ReviewPhoto | None:
    return db.get(ReviewPhoto, photo_id)
 
 
def count_for_review(db: Session, review_id: int) -> int:
    """Pending photos count too: otherwise a customer could upload 100 and wait."""
    stmt = select(func.count()).select_from(ReviewPhoto).where(
        ReviewPhoto.review_id == review_id, ReviewPhoto.status != PhotoStatus.rejected)
    return db.scalar(stmt)
 
 
def approved_for_product(db: Session, product_id: int, limit: int) -> list[ReviewPhoto]:
    """The gallery: approved photos of all reviews of one product, newest first."""
    stmt = (
        select(ReviewPhoto)
        .join(Review)
        .where(Review.product_id == product_id, ReviewPhoto.status == PhotoStatus.approved)
        .options(selectinload(ReviewPhoto.review).selectinload(Review.user))
        .order_by(ReviewPhoto.created_at.desc(), ReviewPhoto.id.desc())
        .limit(limit)
    )
    return list(db.scalars(stmt))
 
 
def by_status(db: Session, status: str, limit: int) -> list[ReviewPhoto]:
    """For the admin: the oldest waiting photo first (first come, first checked)."""
    stmt = select(ReviewPhoto).where(ReviewPhoto.status == status).order_by(ReviewPhoto.id).limit(limit)
    return list(db.scalars(stmt))