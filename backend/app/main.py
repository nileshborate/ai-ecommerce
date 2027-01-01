
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .core.body_limit import BodySizeLimitMiddleware
from .core.config import settings
from .core.errors import register_error_handlers
from .core.logging import setup_logging
from .core.middleware import register_middleware
from .routers import audit_logs, auth, categories, home, product_images, product_page, products, review_photos, reviews, search, system

setup_logging(settings.log_level, settings.log_format)

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    # Episode 030: Swagger remembers the Authorize token after a page refresh
    # (it is kept in the browser's localStorage; fine for local development).
    swagger_ui_parameters={"persistAuthorization": True},
)

register_error_handlers(app)
# Episode 037: added BEFORE the request-id middleware, so it runs INSIDE it
# (the last middleware added runs first) and its 413 answers carry a request id.
# Episode 050: uploads (POST /api/v1/reviews/{id}/photos) may be bigger, nothing else.
app.add_middleware(
    BodySizeLimitMiddleware,
    max_bytes=settings.max_request_body_bytes,
    upload_max_bytes=settings.upload_max_request_bytes,
    upload_path=rf"{settings.api_prefix}/reviews/\d+/photos",
)
register_middleware(app)

# CORS: let the React app (another origin, port 5173) call this API from the browser.
# Added last = runs first, so even error responses get the CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],   # let JavaScript read our request id
)

# Health checks stay at the root: load balancers and monitoring call /health.
app.include_router(system.router)

# Business endpoints are versioned: /api/v1/products, /api/v1/categories, ...
app.include_router(products.router, prefix=settings.api_prefix)
app.include_router(product_images.router, prefix=settings.api_prefix)
app.include_router(categories.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(audit_logs.router, prefix=settings.api_prefix)   # Episode 037
app.include_router(home.router, prefix=settings.api_prefix)   # Episode 043
app.include_router(product_page.router, prefix=settings.api_prefix)   # Episode 046
app.include_router(search.router, prefix=settings.api_prefix)   # Episode 048
app.include_router(reviews.router, prefix=settings.api_prefix)   # Episode 049
app.include_router(review_photos.router, prefix=settings.api_prefix)   # Episode 050

# Episode 050: uploaded files are served from the media folder: /media/reviews/ab12….jpg
# (In production a CDN serves them instead — Episode 178.)
settings.media_path.mkdir(parents=True, exist_ok=True)
app.mount(settings.media_url, StaticFiles(directory=settings.media_path), name="media")
