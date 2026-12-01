from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..models import Category
from ..schemas.category import CategoryRead
 
router = APIRouter(prefix="/categories", tags=["Categories"])
 
 
@router.get("", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    """First endpoint that reads real rows from PostgreSQL."""
    return list(db.scalars(select(Category).order_by(Category.name)))