"""Episode 049: database access for reviews and helpful votes."""
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, selectinload
 
from ..models import Review, ReviewVote
from ..schemas.review import ReviewSort
 
ORDER = {
    ReviewSort.recent: (Review.created_at.desc(), Review.id.desc()),
    ReviewSort.helpful: (Review.helpful_count.desc(), Review.created_at.desc(), Review.id.desc()),
    ReviewSort.highest: (Review.rating.desc(), Review.created_at.desc(), Review.id.desc()),
    ReviewSort.lowest: (Review.rating.asc(), Review.created_at.desc(), Review.id.desc()),
}
 
 
def get(db: Session, review_id: int) -> Review | None:
    return db.get(Review, review_id)
 
 
def get_by_user(db: Session, product_id: int, user_id: int) -> Review | None:
    return db.scalar(select(Review).where(Review.product_id == product_id, Review.user_id == user_id))
 
 
def list_for_product(db: Session, product_id: int, sort: ReviewSort, stars: int | None,
                     page: int, size: int) -> tuple[list[Review], int]:
    where = [Review.product_id == product_id]
    if stars is not None:
        where.append(Review.rating == stars)   # a click on the "4 ★" bar
    total = db.scalar(select(func.count()).select_from(Review).where(*where))
    stmt = (
        select(Review)
        .where(*where)
        .options(selectinload(Review.user), selectinload(Review.photos))   # ONE extra query each, not one per review
        .order_by(*ORDER[sort])
        .offset((page - 1) * size)
        .limit(size)
    )
    return list(db.scalars(stmt)), total
 
 
def star_counts(db: Session, product_id: int) -> dict[int, int]:
    """{5: 80, 4: 25, 1: 3} — GROUP BY rating. Stars without reviews are simply missing."""
    stmt = select(Review.rating, func.count()).where(Review.product_id == product_id).group_by(Review.rating)
    return {stars: n for stars, n in db.execute(stmt).all()}
 
 
def average_and_count(db: Session, product_id: int):
    """(average, count) straight from the reviews table. Average is None when there are none."""
    stmt = select(func.avg(Review.rating), func.count(Review.id)).where(Review.product_id == product_id)
    return db.execute(stmt).one()
 
 
def get_vote(db: Session, review_id: int, user_id: int) -> ReviewVote | None:
    return db.get(ReviewVote, (review_id, user_id))
 
 
def delete_vote(db: Session, review_id: int, user_id: int) -> None:
    db.execute(delete(ReviewVote).where(ReviewVote.review_id == review_id, ReviewVote.user_id == user_id))
 
 
def count_votes(db: Session, review_id: int) -> int:
    return db.scalar(select(func.count()).select_from(ReviewVote).where(ReviewVote.review_id == review_id))
 