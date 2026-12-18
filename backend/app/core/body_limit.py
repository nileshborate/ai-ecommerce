"""Request body size limit (Episode 037).

Without a limit, someone can send a 50 MB "product description". FastAPI reads
the whole body into memory BEFORE validation runs, so max_length on a field
comes too late: the memory is already used. This middleware stops big bodies
at the door with 413 Payload Too Large.

It is a plain ASGI middleware (not @app.middleware) because it must watch the
body WHILE it arrives: a client can leave out Content-Length and send chunks.
"""
import json

from starlette.exceptions import HTTPException

from .logging import request_id_var


class BodyTooLarge(HTTPException):
    """An HTTPException, so FastAPI passes it on and our error handler
    answers in the normal error format (Episode 026)."""

    def __init__(self, max_bytes: int):
        super().__init__(413, f"Request body is too large (max {max_bytes} bytes)")


class BodySizeLimitMiddleware:
    def __init__(self, app, max_bytes: int):
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        # 1. Honest clients say the size first: refuse without reading anything.
        headers = dict(scope.get("headers") or [])
        length = headers.get(b"content-length")
        if length is not None and length.isdigit() and int(length) > self.max_bytes:
            return await self._too_large(send)

        # 2. No (or a lying) Content-Length: count the bytes as they arrive.
        received = 0

        async def limited_receive():
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    raise BodyTooLarge(self.max_bytes)   # becomes a normal 413 error response
            return message

        await self.app(scope, limited_receive, send)

    async def _too_large(self, send):
        request_id = request_id_var.get()
        body = json.dumps({
            "code": "payload_too_large",
            "message": f"Request body is too large (max {self.max_bytes} bytes)",
            "details": [],
            "request_id": request_id,
        }).encode()
        await send({"type": "http.response.start", "status": 413,
                    "headers": [(b"content-type", b"application/json"),
                                (b"content-length", str(len(body)).encode()),
                                (b"x-request-id", request_id.encode())]})
        await send({"type": "http.response.body", "body": body})
