from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..schemas.home import HomeRead
from ..services import home_service
 
router = APIRouter(prefix="/home", tags=["Home"])
 
 
@router.get("", response_model=HomeRead)
def get_home(db: Session = Depends(get_db)):
    """Episode 043: everything the storefront homepage needs, in one request:
    Deals of the Day (with the end time), Best Sellers, New Arrivals and Top Brands."""
    return home_service.get_home(db)