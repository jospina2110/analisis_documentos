import time
from collections import defaultdict
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, calls: int = 30, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.requests: dict[str, list[float]] = defaultdict(list)

    def _clean_old_requests(self, key: str) -> None:
        now = time.time()
        self.requests[key] = [
            ts for ts in self.requests[key] if now - ts < self.period
        ]

    def _get_client_ip(self, request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.url.path in ["/health", "/docs", "/openapi.json"]:
            return await call_next(request)

        client_ip = self._get_client_ip(request)
        self._clean_old_requests(client_ip)

        if len(self.requests[client_ip]) >= self.calls:
            return Response(
                content='{"detail": "Too many requests"}',
                status_code=429,
                headers={"Retry-After": str(self.period)},
            )

        self.requests[client_ip].append(time.time())
        return await call_next(request)