from typing import Annotated
 
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
 
from ..db.session import get_db
from ..schemas.search import SearchHelp, SearchSuggestions
from ..services import search_service
 
# Episode 048: the search box. /search/suggestions is called WHILE the user types (after a short pause).
router = APIRouter(prefix="/search", tags=["Search"])
 
 
@router.get("/suggestions", response_model=SearchSuggestions)
def search_suggestions(
    q: Annotated[str, Query(min_length=2, max_length=50, description="What the user typed so far")],
    limit: Annotated[int, Query(ge=1, le=10, description="How many products")] = 5,
    db: Session = Depends(get_db),
):
    """Products, categories and brands that match the text — for the dropdown under the search box."""
    return search_service.get_suggestions(db, q, limit)
 
 
@router.get("/help", response_model=SearchHelp)
def search_help(db: Session = Depends(get_db)):
    """For the "no results" page: popular categories and best sellers, so the page is never a dead end."""
    return search_service.get_help(db)