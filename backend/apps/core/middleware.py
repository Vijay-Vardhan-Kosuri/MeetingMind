import logging
import time

logger = logging.getLogger("meetingmind.requests")


class RequestLoggingMiddleware:
    """Logs API request method, path, status code, and latency."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = round((time.monotonic() - start) * 1000, 2)
        if request.path.startswith("/api/"):
            user_id = getattr(getattr(request, "user", None), "id", None)
            logger.info(
                "method=%s path=%s status=%s duration_ms=%s user_id=%s",
                request.method,
                request.path,
                response.status_code,
                duration_ms,
                user_id,
            )
        return response


class SecurityHeadersMiddleware:
    """Adds baseline security headers to HTTP responses."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", "DENY")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response
