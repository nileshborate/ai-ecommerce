from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

from ..core.deps import ADMIN_ONLY
from ..db.session import get_db
from ..schemas.product_image import ProductImageCreate, ProductImageRead
from ..services import product_image_service

# Images live UNDER a product: /products/5/images
router = APIRouter(prefix="/products/{product_id}/images", tags=["Product images"])

@router.get("", response_model=list[ProductImageRead])
def list_images(product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_image_service.list_images(db, product_id)

@router.post("", response_model=ProductImageRead, status_code=status.HTTP_201_CREATED, **ADMIN_ONLY)
def add_image(payload: ProductImageCreate, product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_image_service.add_image(db, product_id, payload)

@router.put("/{image_id}/main", response_model=ProductImageRead, **ADMIN_ONLY)
def set_main_image(product_id: int = Path(gt=0), image_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Make this image the main one. The old main image becomes normal."""
    return product_image_service.set_main_image(db, product_id, image_id)

@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT, **ADMIN_ONLY)
def delete_image(product_id: int = Path(gt=0), image_id: int = Path(gt=0), db: Session = Depends(get_db)) -> Response:
    product_image_service.delete_image(db, product_id, image_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)