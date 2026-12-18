"""Request id + access log middleware (Episode 026)."""
import logging
import re
import time
import uuid

from fastapi import FastAPI, Request

from .logging import client_ip_var, request_id_var

logger = logging.getLogger("shopsphere.access")

# Accept a request id sent by the client (or a load balancer) only if it is short and safe.
SAFE_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def register_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_id_and_access_log(request: Request, call_next):
        incoming = request.headers.get("X-Request-ID", "")
        request_id = incoming if SAFE_ID.match(incoming) else uuid.uuid4().hex[:12]
        request.state.request_id = request_id      # for the error handlers
        request_id_var.set(request_id)             # for every log line
        client_ip_var.set(request.client.host if request.client else "-")   # Episode 037

        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("%s %s 500 %.1fms", request.method, request.url.path, duration_ms)
            raise                                  # the 500 handler builds the response
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        logger.info("%s %s %s %.1fms", request.method, request.url.path, response.status_code, duration_ms,
                    extra={"status": response.status_code, "duration_ms": round(duration_ms, 1)})
        return response
