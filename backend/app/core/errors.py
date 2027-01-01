"""One error format for the whole API (Episode 026).
Every error response looks like this, whatever raised it:
    {"code": "not_found", "message": "Product not found", "details": [], "request_id": "a1b2c3d4e5f6"}
The React frontend can then show errors with ONE piece of code.
"""
import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("shopsphere.errors")

# HTTP status → short, stable code the frontend can check (messages may change, codes do not).
CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "payload_too_large",
    415: "unsupported_media_type",   # Episode 050: an upload that is not an allowed image
    422: "unprocessable",
    429: "too_many_requests",
    503: "service_unavailable",
}

def error_response(request: Request, status_code: int, message: str, details: list | None = None,code: str | None = None, headers: dict | None = None) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "-")
    body = {
        "code": code or CODES.get(status_code, "error"),
        "message": message,
        "details": details or [],
        "request_id": request_id,
    }
    return JSONResponse(status_code=status_code, content=body,
                        headers={**(headers or {}), "X-Request-ID": request_id})

async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Our own HTTPException(404/409/422...) and Starlette's (unknown URL, wrong method)."""
    return error_response(request, exc.status_code, str(exc.detail), headers=getattr(exc, "headers", None))

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Pydantic validation failed: list every wrong field in a simple shape."""
    details = [
        {
            "field": ".".join(str(part) for part in err["loc"]),   # e.g. "body.price"
            "message": err["msg"],
            "type": err["type"],
        }
        for err in exc.errors()
    ]
    return error_response(request, 422, "Request validation failed",details, code="validation_error")

async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """A bug. Log the full traceback for us; show the client NO internal details."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return error_response(request, 500,"Something went wrong. Please try again later.", code="internal_error")

def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)