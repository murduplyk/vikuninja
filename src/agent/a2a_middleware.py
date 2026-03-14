from __future__ import annotations

from typing import Iterable

from starlette.datastructures import Headers

from src.request_context import reset_api_key, set_api_key


def _extract_bearer(auth_header: str | None) -> str | None:
    if not auth_header:
        return None
    parts = auth_header.strip().split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


class ApiKeyHeaderMiddleware:
    def __init__(self, app, header_names: Iterable[str] | None = None) -> None:
        self.app = app
        self.header_names = tuple(h.lower() for h in (header_names or ("x-api-key", "authorization")))

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        api_key: str | None = None

        if "x-api-key" in self.header_names:
            api_key = headers.get("x-api-key")

        if not api_key and "authorization" in self.header_names:
            api_key = _extract_bearer(headers.get("authorization"))

        token = set_api_key(api_key)
        try:
            await self.app(scope, receive, send)
        finally:
            reset_api_key(token)
