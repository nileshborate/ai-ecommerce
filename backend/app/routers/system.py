from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from ..core.config import settings
from ..db import session

router = APIRouter()

@router.get("/health", tags=["Health"])
def health_check() -> dict[str,str]:
    return {"status":"ok","message": "ShopSphere backend is running!"}

@router.get("/health/db", tags=["Health"])
def database_health() -> dict[str, str]:
    try:
        version = session.get_database_version()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not reachable",
        )
    return {"database": "ok", "version": version}

@router.get("/about", tags=["General"])
def about() -> dict[str, str]:
        return {
        "project": "ShopSphere",
        "api_version": settings.app_version,
        "environment": settings.environment,
    }