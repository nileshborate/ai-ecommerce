from fastapi import HTTPException, status
from sqlalchemy.orm import Session
 
from ..models import ProductImage
from ..schemas.product_image import ProductImageCreate
from .product_service import get_product

def _get_image(db: Session, product_id: int, image_id: int) -> ProductImage:
    image = db.get(ProductImage, image_id)
    # The image must belong to THIS product: /products/1/images/7 must not touch product 2's image.
    if image is None or image.product_id != product_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")
    return image

def _clear_main(db: Session, images: list[ProductImage]) -> None:
    for img in images:
        img.is_main = False
    db.flush()   # send "is_main = false" NOW, before another row becomes main (unique index)
    
def list_images(db: Session, product_id: int) -> list[ProductImage]:
    return get_product(db, product_id).images

def add_image(db: Session, product_id: int, payload: ProductImageCreate) -> ProductImage:
    product = get_product(db, product_id)
    # The first image is always the main one, so every product with images has a main image.
    make_main = payload.is_main or not product.images
    if make_main:
        _clear_main(db, product.images)
    position = max((img.position for img in product.images), default=-1) + 1   # add at the end
    image = ProductImage(url=str(payload.url), alt_text=payload.alt_text, position=position, is_main=make_main)
    product.images.append(image)
    db.commit()
    db.refresh(image)
    return image

def set_main_image(db: Session, product_id: int, image_id: int) -> ProductImage:
    image = _get_image(db, product_id, image_id)
    _clear_main(db, image.product.images)
    image.is_main = True
    db.commit()
    db.refresh(image)
    return image

def delete_image(db: Session, product_id: int, image_id: int) -> None:
    image = _get_image(db, product_id, image_id)
    product = image.product
    was_main = image.is_main
    product.images.remove(image)   # delete-orphan: the row is deleted
    db.flush()                     # DELETE first, then pick the new main image
    if was_main and product.images:
        product.images[0].is_main = True   # the next image in display order
    db.commit()