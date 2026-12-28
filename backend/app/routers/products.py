from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session
from typing import Annotated
from ..core.deps import ADMIN_ONLY, AdminUser
from ..db.session import get_db
from ..schemas.common import Page
from ..schemas.product import ProductCreate, ProductFilters, ProductPatch, ProductRead
from ..services import product_service
from ..schemas.listing import ProductFacets

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("", response_model=Page[ProductRead])
def list_products(filters: Annotated[ProductFilters, Query()], db: Session = Depends(get_db)):
    """Store product list: filters, sort and pagination in one request."""
    return product_service.list_products(db, filters)

# Episode 045: BEFORE "/{product_id}" — routes are checked top to bottom, and "facets" is not a number.
@router.get("/facets", response_model=ProductFacets)
def product_facets(filters: Annotated[ProductFilters, Query()], db: Session = Depends(get_db)):
    """Brand counts and price range for the listing page filters (same filters as the list)."""
    return product_service.get_facets(db, filters)

@router.get("/{product_id}",response_model=ProductRead)
def get_product(product_id:int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.get_product(db,product_id)

#POST Method - To add record
@router.post("", response_model=ProductRead,status_code=status.HTTP_201_CREATED, **ADMIN_ONLY)
def create_product(payload: ProductCreate, admin: AdminUser, db: Session = Depends(get_db)):
    return product_service.create_product(db, payload, actor=admin)

#PUT - to update entire object
@router.put("/{product_id}", response_model=ProductRead, **ADMIN_ONLY)
def replace_product(payload: ProductCreate, admin: AdminUser,
    product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.replace_product(db, product_id, payload, actor=admin)

#PATCH - Partial update
@router.patch("/{product_id}", response_model=ProductRead, **ADMIN_ONLY)
def patch_product(payload: ProductPatch, admin: AdminUser, product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.patch_product(db, product_id, payload, actor=admin)

#DELETE - to remove object
@router.delete("/{product_id}",status_code=status.HTTP_204_NO_CONTENT, **ADMIN_ONLY)
def delete_product(admin: AdminUser, product_id: int = Path(gt=0), db: Session = Depends(get_db)) -> Response:
    product_service.delete_product(db, product_id, actor=admin)
    return Response(status_code=status.HTTP_204_NO_CONTENT)