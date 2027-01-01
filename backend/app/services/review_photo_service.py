"""Episode 050: photos with a review — upload, moderation, gallery."""
import secrets
 
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session
 
from ..core.config import settings
from ..core.images import ImageError, clean_image
from ..core.storage import LocalStorage
from ..models import PhotoStatus, ReviewPhoto, Role, User
from ..repositories import review_photo_repository as repo
from ..schemas.review import GalleryPhoto, ReviewPhotoRead
from . import product_service
from .review_service import author_name, get_review
 
GALLERY_LIMIT = 24
 
 
def to_read(photo: ReviewPhoto, storage: LocalStorage) -> ReviewPhotoRead:
    return ReviewPhotoRead(
        id=photo.id, review_id=photo.review_id, url=storage.url(photo.storage_key), width=photo.width,
        height=photo.height, status=photo.status, content_type=photo.content_type,
        size_bytes=photo.size_bytes, created_at=photo.created_at,
    )
 
 
async def read_limited(file: UploadFile, max_bytes: int) -> bytes:
    """Read at most max_bytes + 1: enough to know "too big" without reading 2 GB into memory."""
    data = await file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE,
                            f"The photo is too big (max {max_bytes // 1_048_576} MB)")
    if not data:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "The file is empty")
    return data
 
 
async def upload_photo(db: Session, review_id: int, file: UploadFile, user: User, storage: LocalStorage) -> ReviewPhotoRead:
    review = get_review(db, review_id)
    if review.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only add photos to your own review")
    if repo.count_for_review(db, review.id) >= settings.review_photos_per_review:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            f"A review can have at most {settings.review_photos_per_review} photos")
 
    raw = await read_limited(file, settings.review_photo_max_bytes)
    try:
        image = clean_image(raw, settings.review_photo_max_pixels)   # is it REALLY an image?
    except ImageError as exc:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, str(exc))
 
    # OUR name, never the user's: random (cannot be guessed) and safe ("../../x.py" is impossible)
    key = f"reviews/{secrets.token_hex(16)}.{image.extension}"
    storage.save(key, image.data)
    photo = ReviewPhoto(review_id=review.id, storage_key=key, content_type=image.content_type,
                        size_bytes=len(image.data), width=image.width, height=image.height)
    db.add(photo)
    try:
        db.commit()
    except Exception:
        storage.delete(key)    # no row → no file left behind
        raise
    db.refresh(photo)
    return to_read(photo, storage)
 
 
def get_photo(db: Session, photo_id: int) -> ReviewPhoto:
    photo = repo.get(db, photo_id)
    if photo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found")
    return photo
 
 
def delete_photo(db: Session, photo_id: int, user: User, storage: LocalStorage) -> None:
    photo = get_photo(db, photo_id)
    if photo.review.user_id != user.id and user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only delete your own photos")
    key = photo.storage_key
    db.delete(photo)
    db.commit()
    storage.delete(key)        # first the row (can be undone), then the file
 
 
def gallery(db: Session, product_id: int, storage: LocalStorage) -> list[GalleryPhoto]:
    product_service.get_product(db, product_id)
    return [
        GalleryPhoto(id=p.id, url=storage.url(p.storage_key), width=p.width, height=p.height,
                     review_id=p.review_id, rating=p.review.rating, author=author_name(p.review.user))
        for p in repo.approved_for_product(db, product_id, GALLERY_LIMIT)
    ]
 
 
# ---------- admin: moderation ----------
def list_for_moderation(db: Session, photo_status: PhotoStatus, storage: LocalStorage) -> list[ReviewPhotoRead]:
    return [to_read(p, storage) for p in repo.by_status(db, photo_status, 50)]
 
 
def moderate(db: Session, photo_id: int, new_status: str, storage: LocalStorage) -> ReviewPhotoRead:
    photo = get_photo(db, photo_id)
    photo.status = new_status
    db.commit()
    db.refresh(photo)
    return to_read(photo, storage)