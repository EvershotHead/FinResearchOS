"""Request logging middleware - logs API requests and records metrics."""
import hashlib
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from ..services.ops.ops_service import ops_service


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs API requests and records metrics."""

    SLOW_REQUEST_THRESHOLD_MS = 1000

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Process request
        response = await call_next(request)

        # Calculate latency
        latency_ms = int((time.time() - start_time) * 1000)

        # Get request_id
        request_id = getattr(request.state, "request_id", None)

        # Hash client IP
        client_ip = request.client.host if request.client else None
        ip_hash = hashlib.sha256(client_ip.encode()).hexdigest()[:16] if client_ip else None

        # Record metric
        metric = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "latency_ms": latency_ms,
            "client_ip_hash": ip_hash,
            "user_agent": request.headers.get("user-agent", "")[:200],
            "created_at": time.time(),
        }

        try:
            ops_service.record_request_metric(metric)
        except Exception:
            pass  # Don't fail request if metrics fail

        # Log slow requests
        if latency_ms > self.SLOW_REQUEST_THRESHOLD_MS:
            try:
                ops_service.write_log(
                    "WARNING",
                    f"Slow request: {request.method} {request.url.path} took {latency_ms}ms",
                    logger="api_monitor",
                    request_id=request_id,
                    module="ops",
                    context={"latency_ms": latency_ms, "path": request.url.path},
                )
            except Exception:
                pass

        # Log error responses
        if response.status_code >= 500:
            try:
                ops_service.record_error(
                    error_type="HTTP_ERROR",
                    message=f"Server error: {request.method} {request.url.path} returned {response.status_code}",
                    request_id=request_id,
                    module="api",
                    path=request.url.path,
                )
            except Exception:
                pass

        return response
