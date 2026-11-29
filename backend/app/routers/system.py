from fastapi import APIRouter

from ..core.config import settings

router = APIRouter()

@router.get("/health", tags=["Health"])
def health_check() -> dict[str,str]:
    return {"status":"ok","message": "ShopSphere backend is running!"}

@router.get("/about", tags=["General"])
def about() -> dict[str, str]:
        return {
        "project": "ShopSphere",
        "api_version": settings.app_version,
        "environment": settings.environment,
    }