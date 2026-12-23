import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings


logger = logging.getLogger("ghumantey.requests")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log each request with timing and a request ID without logging secrets."""

    async def dispatch(self, request, call_next):
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
        started_at = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            logger.exception(
                "request_failed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": 500,
                    "duration_ms": duration_ms,
                    "environment": settings.ENVIRONMENT,
                },
            )
            raise

        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
        response.headers["X-Request-ID"] = request_id

        logger.info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "environment": settings.ENVIRONMENT,
            },
        )

        return response
