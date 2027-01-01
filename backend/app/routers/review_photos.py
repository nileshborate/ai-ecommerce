from typing import Annotated
 
from fastapi import APIRouter, Depends, File, Path, Response, UploadFile, status
from sqlalchemy.orm import Session
 
from ..core.deps import AdminUser, get_current_user
from ..core.storage import LocalStorage, get_storage
from ..db.session import get_db
from ..models import PhotoStatus, User
from ..schemas.review import GalleryPhoto, PhotoModeration, ReviewPhotoRead
from ..services import review_photo_service as service
 
# Episode 050: photos with a review. Upload = multipart/form-data (a file), not JSON.
router = APIRouter(tags=["Review photos"])
 
CurrentUser = Annotated[User, Depends(get_current_user)]
Storage = Annotated[LocalStorage, Depends(get_storage)]
 
 
@router.post(
    "/reviews/{review_id}/photos", response_model=ReviewPhotoRead, status_code=status.HTTP_201_CREATED,
    responses={413: {"description": "Photo too big"}, 415: {"description": "Not a JPEG, PNG or WebP image"},
               409: {"description": "Too many photos"}},
)
async def upload_photo(
    user: CurrentUser,
    storage: Storage,
    file: Annotated[UploadFile, File(description="JPEG, PNG or WebP, max 3 MB")],
    review_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    """Add a photo to YOUR review. It is shown after an admin approves it."""
    return await service.upload_photo(db, review_id, file, user, storage)
 
 
@router.delete("/review-photos/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(user: CurrentUser, storage: Storage, photo_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Delete your photo (an admin may delete any photo)."""
    service.delete_photo(db, photo_id, user, storage)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
 
 
@router.get("/products/{product_id}/review-photos", response_model=list[GalleryPhoto])
def product_gallery(storage: Storage, product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """ "Customer photos" on the product page: approved photos only, newest first."""
    return service.gallery(db, product_id, storage)
 
 
# ---------- admin ----------
@router.get("/admin/review-photos", response_model=list[ReviewPhotoRead])
def photos_to_moderate(_: AdminUser, storage: Storage, status: PhotoStatus = PhotoStatus.pending,
                       db: Session = Depends(get_db)):
    """The moderation queue: pending photos, oldest first."""
    return service.list_for_moderation(db, status, storage)
 
 
@router.patch("/admin/review-photos/{photo_id}", response_model=ReviewPhotoRead)
def moderate_photo(payload: PhotoModeration, _: AdminUser, storage: Storage, photo_id: int = Path(gt=0),
                   db: Session = Depends(get_db)):
    """Approve (shown to shoppers) or reject (never shown)."""
    return service.moderate(db, photo_id, payload.status, storage)