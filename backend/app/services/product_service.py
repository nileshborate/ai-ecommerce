import logging
import math
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Category, Product, User
from ..repositories import product_repository as repo
from ..schemas.common import Page
from ..schemas.product import ProductCreate, ProductFilters, ProductPatch, ProductRead
from . import audit_service
from ..schemas.home import BrandCount
from ..schemas.listing import ProductFacets

# Child of the "shopsphere" logger: same handler, same format, same request id.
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

def get_products_by_ids(db: Session, ids: list[int]) -> list[Product]:
    """Episode 047: Recently Viewed. Duplicates removed, the first position wins."""
    return repo.get_many(db, list(dict.fromkeys(ids)))   # dict keeps the order, drops repeats

def get_facets(db: Session, filters: ProductFilters) -> ProductFacets:
    """Episode 045: brand counts + price range for the filter sidebar."""
    lo, hi = repo.price_bounds(db, filters)
    return ProductFacets(
        brands=[BrandCount(name=b, product_count=n) for b, n in repo.brand_facets(db, filters)],
        min_price=lo,
        max_price=hi,
    )


def _ensure_category(db: Session, category_id: int) -> None:
    if db.get(Category, category_id) is None:
        raise HTTPException(status_code=422, detail="Category does not exist")

def _ensure_unique_sku(db: Session, sku: str, *, except_id: int | None = None) -> None:
    existing = repo.get_by_sku(db, sku)
    if existing is not None and existing.id != except_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")

def _commit(db: Session, *, flush_only: bool = False) -> None:
    """Save the transaction. If the database rejects it, undo everything.
    flush_only (Episode 037): send the SQL now but keep the transaction open."""
    try:
        db.flush() if flush_only else db.commit()
    except IntegrityError as exc:
        db.rollback()
        logger.warning("Database rejected the change: %s", exc.orig.__class__.__name__)
        # Two requests with the same SKU at the same moment: the UNIQUE constraint wins.
        if "sku" in str(exc.orig):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")
        # Any other database rule (CHECK constraints such as mrp >= price).
        raise HTTPException(status_code=422, detail="Product breaks a database rule")

# Episode 037: the fields an admin can change, as they are now (for the audit log).
AUDITED_FIELDS = tuple(ProductCreate.model_fields)


def _snapshot(product: Product) -> dict:
    return {field: getattr(product, field) for field in AUDITED_FIELDS}


def create_product(db: Session, payload: ProductCreate, actor: User | None = None) -> Product:
    _ensure_category(db, payload.category_id)
    _ensure_unique_sku(db, payload.sku)
    product = repo.add(db, Product(**payload.model_dump()))
    _commit(db, flush_only=True)   # Episode 037: get product.id now, for the audit row
    audit_service.record(db, "product.created", actor=actor, entity_type="product",
                         entity_id=product.id, changes=payload.model_dump())
    _commit(db)              # product + audit row: one transaction
    db.refresh(product)  # load id, created_at, updated_at written by PostgreSQL
    logger.info("Product created: id=%s sku=%s", product.id, product.sku)
    return product

def replace_product(db: Session, product_id: int, payload: ProductCreate, actor: User | None = None) -> Product:
    product = get_product(db, product_id)
    _ensure_category(db, payload.category_id)
    _ensure_unique_sku(db, payload.sku, except_id=product_id)
    before = _snapshot(product)
    for field, value in payload.model_dump().items():
        setattr(product, field, value)
    _audit_update(db, product, before, actor)
    _commit(db)
    db.refresh(product)
    return product

def _audit_update(db: Session, product: Product, before: dict, actor: User | None) -> None:
    changes = audit_service.diff(before, _snapshot(product))
    if changes:              # nothing really changed: nothing to log
        audit_service.record(db, "product.updated", actor=actor, entity_type="product",
                             entity_id=product.id, changes=changes)


def patch_product(db: Session, product_id: int, payload: ProductPatch, actor: User | None = None) -> Product:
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
    before = _snapshot(product)
    for field, value in changes.items():
        setattr(product, field, value)
    _audit_update(db, product, before, actor)
    _commit(db)
    db.refresh(product)
    return product

def delete_product(db: Session, product_id: int, actor: User | None = None) -> None:
    product = get_product(db, product_id)
    # The product row is gone after this, so the log keeps what it was.
    audit_service.record(db, "product.deleted", actor=actor, entity_type="product",
                         entity_id=product.id, changes=_snapshot(product))
    repo.delete(db, product)
    _commit(db)
    logger.info("Product deleted: id=%s sku=%s", product_id, product.sku)
