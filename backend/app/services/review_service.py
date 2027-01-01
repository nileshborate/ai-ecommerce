"""Episode 049: ratings & reviews.
 
The product keeps a COPY of its rating (average + count) in products.rating / rating_count:
every product card shows it, and sorting and filtering use it, so counting reviews on every
page would be slow. The copy is recalculated in the SAME transaction as every review change,
so it can never be out of date.
"""
from decimal import ROUND_HALF_UP, Decimal
 
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
 
from ..core.storage import storage
from ..models import PhotoStatus, Product, Review, ReviewPhoto, ReviewVote, Role, User
from ..repositories import review_repository as repo
from ..schemas.common import Page
from ..schemas.review import HelpfulVote, ReviewCreate, ReviewPhotoPublic, ReviewRead, ReviewSort, ReviewSummary, ReviewUpdate, StarCount
from . import product_service

ONE_DECIMAL = Decimal("0.1")
 
 
def author_name(user: User) -> str:
    """ "Nilesh Hanumant Borate" → "Nilesh B." — friendly, and never the email address."""
    parts = user.full_name.split()
    if not parts:
        return "ShopSphere customer"
    return parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1][0].upper()}."
 
 
def to_read(review: Review) -> ReviewRead:
    return ReviewRead(
        id=review.id, product_id=review.product_id, rating=review.rating, title=review.title,
        body=review.body, author=author_name(review.user), is_verified_purchase=review.is_verified_purchase,
        helpful_count=review.helpful_count, created_at=review.created_at, updated_at=review.updated_at,
        # Episode 050: shoppers only ever get APPROVED photos
        photos=[ReviewPhotoPublic(id=p.id, url=storage.url(p.storage_key), width=p.width, height=p.height)
                for p in review.photos if p.status == PhotoStatus.approved],
    )
 
 
def refresh_product_rating(db: Session, product: Product) -> None:
    """Recalculate the copy on the product: 4.333 → 4.3. No reviews → 0.0 and 0."""
    average, count = repo.average_and_count(db, product.id)
    product.rating = Decimal(average or 0).quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP)
    product.rating_count = count
 
 
def get_review(db: Session, review_id: int) -> Review:
    review = repo.get(db, review_id)
    if review is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Review not found")
    return review
 
 
# ---------- reading (public) ----------
def list_reviews(db: Session, product_id: int, sort: ReviewSort, stars: int | None, page: int, size: int) -> Page[ReviewRead]:
    product_service.get_product(db, product_id)   # 404 for a product that does not exist
    items, total = repo.list_for_product(db, product_id, sort, stars, page, size)
    return Page[ReviewRead](items=[to_read(r) for r in items], total=total, page=page, size=size,
                            pages=-(-total // size))   # ceil without math: 11 reviews / 5 = 3 pages
 
 
def get_summary(db: Session, product_id: int) -> ReviewSummary:
    product_service.get_product(db, product_id)
    counts = repo.star_counts(db, product_id)
    total = sum(counts.values())
    average = Decimal(sum(stars * n for stars, n in counts.items()) / total) if total else Decimal(0)
    return ReviewSummary(
        product_id=product_id,
        average=average.quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP),
        count=total,
        breakdown=[StarCount(stars=s, count=counts.get(s, 0)) for s in (5, 4, 3, 2, 1)],
    )
 
 
# ---------- writing (logged in) ----------
def create_review(db: Session, product_id: int, data: ReviewCreate, user: User) -> ReviewRead:
    product = product_service.get_product(db, product_id)
    if repo.get_by_user(db, product_id, user.id) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "You already reviewed this product. Edit your review instead.")
    review = Review(product_id=product_id, user_id=user.id, **data.model_dump())
    db.add(review)
    try:
        db.flush()   # the UNIQUE constraint is checked here (two requests at the same moment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "You already reviewed this product. Edit your review instead.")
    refresh_product_rating(db, product)
    db.commit()      # review + new product rating: one transaction
    db.refresh(review)
    return to_read(review)
 
 
def update_review(db: Session, review_id: int, data: ReviewUpdate, user: User) -> ReviewRead:
    review = get_review(db, review_id)
    if review.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only edit your own review")
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(review, field, value)
    db.flush()
    refresh_product_rating(db, product_service.get_product(db, review.product_id))
    db.commit()
    db.refresh(review)
    return to_read(review)
 
 
def delete_review(db: Session, review_id: int, user: User) -> None:
    review = get_review(db, review_id)
    # The author may delete it, and an admin may remove it (spam, abuse).
    if review.user_id != user.id and user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only delete your own review")
    product = product_service.get_product(db, review.product_id)
    keys = list(db.scalars(select(ReviewPhoto.storage_key).where(ReviewPhoto.review_id == review.id)))   # Episode 050: remember the files first
    db.delete(review)
    db.flush()
    refresh_product_rating(db, product)
    db.commit()
    for key in keys:          # the rows are gone (CASCADE): now delete the files too
        storage.delete(key)
 
 
# ---------- "Was this helpful?" ----------
def _vote_result(db: Session, review: Review, user: User) -> HelpfulVote:
    review.helpful_count = repo.count_votes(db, review.id)   # the copy, from the real rows
    db.commit()
    return HelpfulVote(review_id=review.id, helpful_count=review.helpful_count,
                       voted=repo.get_vote(db, review.id, user.id) is not None)
 
 
def vote_helpful(db: Session, review_id: int, user: User) -> HelpfulVote:
    """PUT: safe to repeat. Voting twice is still ONE vote (the primary key allows one row)."""
    review = get_review(db, review_id)
    if review.user_id == user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You cannot vote for your own review")
    if repo.get_vote(db, review.id, user.id) is None:
        db.add(ReviewVote(review_id=review.id, user_id=user.id))
        try:
            db.flush()
        except IntegrityError:   # the same vote at the same moment: it already exists, fine
            db.rollback()
            review = get_review(db, review_id)
    return _vote_result(db, review, user)
 
 
def remove_helpful(db: Session, review_id: int, user: User) -> HelpfulVote:
    review = get_review(db, review_id)
    repo.delete_vote(db, review.id, user.id)   # no vote? nothing happens (also safe to repeat)
    db.flush()
    return _vote_result(db, review, user)