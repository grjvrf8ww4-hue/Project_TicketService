import logging
import time


logger = logging.getLogger(
    "ticket_service",
)


class RequestLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started_at = time.perf_counter()

        response = self.get_response(
            request,
        )

        duration_ms = (
            time.perf_counter() - started_at
        ) * 1000

        user_name = (
            request.user.username
            if hasattr(request, "user")
            and request.user.is_authenticated
            else "anonymous"
        )

        logger.info(
            "%s %s status=%s user=%s time=%.2fms",
            request.method,
            request.path,
            response.status_code,
            user_name,
            duration_ms,
        )

        return response