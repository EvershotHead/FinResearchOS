"""Request context middleware - adds request_id to all requests."""
import time
import uuid
from datetime import datetime

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Middleware that adds request_id and timing to requests."""

    async def dispatch(self, request: Request, call_next):
        # Generate or read request_id
        request_id = request.headers.get("X-Request-ID")
        if not request_id:
            request_id = f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

        # Store in request state
        request.state.request_id = request_id
        request.state.start_time = time.time()

        # Process request
        response = await call_next(request)

        # Add request_id to response headers
        response.headers["X-Request-ID"] = request_id

        return response
