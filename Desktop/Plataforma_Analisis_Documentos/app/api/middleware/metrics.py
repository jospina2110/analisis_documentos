import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


REQUEST_COUNT = 0
REQUEST_LATENCY = 0.0
ERROR_COUNT = 0


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        global REQUEST_COUNT, REQUEST_LATENCY, ERROR_COUNT

        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time

        REQUEST_COUNT += 1
        REQUEST_LATENCY += duration

        if response.status_code >= 400:
            ERROR_COUNT += 1

        return response


def get_metrics() -> dict:
    return {
        "requests_total": REQUEST_COUNT,
        "requests_latency_seconds": round(REQUEST_LATENCY, 4),
        "errors_total": ERROR_COUNT,
    }