from fastapi import APIRouter, Path, Query, Response, status

from ..schemas.product import Product, ProductCreate, ProductPatch
from ..services import product_service

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("",response_model=list[Product])
def list_products(
        category: str | None = None,
        in_stock: bool | None = None,
        limit:int = Query(default=10,ge=1,le=50)
    ) -> list[Product]:
    return product_service.list_products(category,in_stock,limit)

@router.get("/{product_id}",response_model=Product)
def get_product(product_id:int = Path(gt=0)) -> Product:
    return product_service.find_product(product_id)

#POST Method - To add record
@router.post("", response_model=Product,status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate) -> Product:
    return product_service.create_product(payload)

#PUT - to update entire object
@router.put("/{product_id}", response_model=Product)
def replace_product(payload: ProductCreate,
    product_id: int = Path(gt=0)) -> Product:
    return product_service.replace_product(product_id,payload)

#PATCH - Partial update
@router.patch("/{product_id}", response_model=Product)
def patch_product(payload: ProductPatch,product_id: int = Path(gt=0)) -> Product:
    return product_service.patch_product(product_id,payload)

#DELETE - to remove object
@router.delete("/{product_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int = Path(gt=0)) -> Response:
    product_service.delete_product(product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)