from fastapi import FastAPI

from .core.config import settings
from .routers import categories, product_images, products, system

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
)

app.include_router(system.router)
app.include_router(products.router)
app.include_router(product_images.router)  
app.include_router(categories.router)
