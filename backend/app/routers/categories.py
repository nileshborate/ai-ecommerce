from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from ..core.deps import ADMIN_ONLY
from ..db.session import get_db
from ..schemas.category import CategoryCreate, CategoryMove, CategoryRead, CategoryTree
from ..services import category_service

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    """All categories as a flat list, sorted by name."""
    return category_service.list_categories(db)

@router.get("/tree", response_model=list[CategoryTree])
def category_tree(db: Session = Depends(get_db)):
    """Categories nested like a store menu: Electronics > Audio."""
    return category_service.get_tree(db)

@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED, **ADMIN_ONLY)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    return category_service.create_category(db, payload)

@router.patch("/{category_id}/parent", response_model=CategoryRead, **ADMIN_ONLY)
def move_category(payload: CategoryMove, category_id: int = Path(gt=0), db: Session = Depends(get_db)):
    """Move a category under another one (parent_id) or to the top level (null)."""
    return category_service.move_category(db, category_id, payload)