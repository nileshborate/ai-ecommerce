from fastapi import HTTPException, status
from ..data.product_store import PRODUCTS
from ..schemas.product import Product, ProductCreate, ProductPatch

def find_product(product_id: int) -> Product:
    for product in PRODUCTS:
        if product.id == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")

def check_unique_sku(sku: str, *, except_id: int | None = None) -> None:
    if any(p.sku == sku and p.id != except_id for p in PRODUCTS):
        raise HTTPException(status_code=409, detail="SKU already exists")

def list_products(category: str | None, in_stock: bool | None, limit: int) -> list[Product]:
    results = PRODUCTS
    if category is not None:
        results = [p for p in results if p.category.casefold() == category.casefold()]
    if in_stock is not None:
        results = [p for p in results if p.in_stock == in_stock]
    return results[:limit]

def create_product(payload: ProductCreate) -> Product:
    check_unique_sku(payload.sku)
    new_id = max((p.id for p in PRODUCTS), default=0) + 1
    product = Product(id=new_id, **payload.model_dump())
    PRODUCTS.append(product)
    return product

def replace_product(product_id: int, payload: ProductCreate) -> Product:
    previous = find_product(product_id)
    check_unique_sku(payload.sku, except_id=product_id)
    updated = Product(id=product_id, **payload.model_dump())
    PRODUCTS[PRODUCTS.index(previous)] = updated
    return updated

def patch_product(product_id: int, payload: ProductPatch) -> Product:
    previous = find_product(product_id)
    changes = payload.model_dump(exclude_unset=True)
    if "sku" in changes:
        check_unique_sku(changes["sku"], except_id=product_id)
    updated = Product.model_validate({**previous.model_dump(), **changes})
    PRODUCTS[PRODUCTS.index(previous)] = updated
    return updated

def delete_product(product_id: int) -> None:
    PRODUCTS.remove(find_product(product_id))
