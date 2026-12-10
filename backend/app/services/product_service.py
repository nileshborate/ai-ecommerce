import math
import logging
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Category, Product
from ..repositories import product_repository as repo
from ..schemas.common import Page
from ..schemas.product import ProductCreate, ProductFilters, ProductPatch, ProductRead

logger = logging.getLogger("shopsphere.products")

def get_product(db: Session, product_id: int) -> Product:
    product = repo.get(db, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product

def list_products(db: Session, filters: ProductFilters) -> Page[ProductRead]:
    items, total = repo.list_products(db, filters)
    return Page[ProductRead](
        items=[ProductRead.model_validate(p) for p in items],
        total=total,
        page=filters.page,
        size=filters.size,
        pages=math.ceil(total / filters.size),
    )

def _ensure_category(db: Session, category_id: int) -> None:
    if db.get(Category, category_id) is None:
        raise HTTPException(status_code=422, detail="Category does not exist")

def _ensure_unique_sku(db: Session, sku: str, *, except_id: int | None = None) -> None:
    existing = repo.get_by_sku(db, sku)
    if existing is not None and existing.id != except_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")

def _commit(db: Session) -> None:
    """Save the transaction. If the database rejects it, undo everything."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        logger.warning("Database rejected the change: %s", exc.orig.__class__.__name__)
        # Two requests with the same SKU at the same moment: the UNIQUE constraint wins.
        if "sku" in str(exc.orig):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")
        # Any other database rule (CHECK constraints such as mrp >= price).
        raise HTTPException(status_code=422, detail="Product breaks a database rule")

def create_product(db: Session, payload: ProductCreate) -> Product:
    _ensure_category(db, payload.category_id)
    _ensure_unique_sku(db, payload.sku)
    product = repo.add(db, Product(**payload.model_dump()))
    _commit(db)
    db.refresh(product)  # load id, created_at, updated_at written by PostgreSQL
    logger.info("Product created: id=%s sku=%s", product.id, product.sku)
    return product

def replace_product(db: Session, product_id: int, payload: ProductCreate) -> Product:
    product = get_product(db, product_id)
    _ensure_category(db, payload.category_id)
    _ensure_unique_sku(db, payload.sku, except_id=product_id)
    for field, value in payload.model_dump().items():
        setattr(product, field, value)
    _commit(db)
    db.refresh(product)
    return product

def patch_product(db: Session, product_id: int, payload: ProductPatch) -> Product:
    product = get_product(db, product_id)
    changes = payload.model_dump(exclude_unset=True)
    if "category_id" in changes:
        _ensure_category(db, changes["category_id"])
    if "sku" in changes:
        _ensure_unique_sku(db, changes["sku"], except_id=product_id)
    # Check MRP >= price with the NEW values (sent) or the CURRENT values (not sent).
    new_price = changes.get("price", product.price)
    new_mrp = changes.get("mrp", product.mrp)
    if new_mrp < new_price:
        raise HTTPException(status_code=422, detail="MRP cannot be less than the selling price")   
    for field, value in changes.items():
        setattr(product, field, value)
    _commit(db)
    db.refresh(product)
    return product

def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id)
    repo.delete(db, product)
    _commit(db)
    logger.info("Product deleted: id=%s sku=%s", product_id, product.sku)
