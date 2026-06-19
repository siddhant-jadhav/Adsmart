"""
Request/Response Logging Middleware

Logs every incoming request with method, path, status code, and duration.
Useful for debugging, performance monitoring, and audit trails.
"""

import time
import logging

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("adsmart.access")


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs each HTTP request/response cycle.

    Log format:
        [METHOD] /path → STATUS_CODE (DURATION_MS ms)
    """

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        start_time = time.time()

        # Process the request
        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = round((time.time() - start_time) * 1000, 2)
            logger.error(
                f"[{request.method}] {request.url.path} → ERROR ({duration_ms} ms) - {exc}"
            )
            raise

        # Calculate duration
        duration_ms = round((time.time() - start_time) * 1000, 2)

        # Log the request
        log_message = (
            f"[{request.method}] {request.url.path} → {response.status_code} "
            f"({duration_ms} ms)"
        )

        if response.status_code >= 500:
            logger.error(log_message)
        elif response.status_code >= 400:
            logger.warning(log_message)
        else:
            logger.info(log_message)

        # Add timing header to response
        response.headers["X-Process-Time-Ms"] = str(duration_ms)

        return response
