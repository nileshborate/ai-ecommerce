from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..schemas.product import ProductCreate, ProductPatch, ProductRead
from ..services import product_service

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("",response_model=list[ProductRead])
def list_products(
        category: str | None = Query(default=None, description="Category slug, e.g. electronics"),
        in_stock: bool | None = None,
        limit: int = Query(default=10, ge=1, le=50),
        db: Session = Depends(get_db),
    ):
    return product_service.list_products(db,category,in_stock,limit)

@router.get("/{product_id}",response_model=ProductRead)
def get_product(product_id:int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.get_product(db,product_id)

#POST Method - To add record
@router.post("", response_model=ProductRead,status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_product(db,payload)

#PUT - to update entire object
@router.put("/{product_id}", response_model=ProductRead)
def replace_product(payload: ProductCreate,
    product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.replace_product(db,product_id,payload)

#PATCH - Partial update
@router.patch("/{product_id}", response_model=ProductRead)
def patch_product(payload: ProductPatch,product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return product_service.patch_product(db,product_id,payload)

#DELETE - to remove object
@router.delete("/{product_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int = Path(gt=0), db: Session = Depends(get_db)) -> Response:
    product_service.delete_product(db,product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)