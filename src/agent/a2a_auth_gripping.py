from __future__ import annotations

from typing import Callable, Iterable

_AUTH_TOKEN: dict[str, str] | None = None


def token_provider() -> str | None:
    return _AUTH_TOKEN or None


class AuthGrippingMiddleware:

    def __init__(self, app: Callable) -> None:
        self.app = app

    async def __call__(self, scope: dict, receive: Callable, send: Callable) -> None:
        if scope.get("type") == "http":
            raw_headers: Iterable[tuple[bytes, bytes]] = scope.get("headers", [])
            global _AUTH_TOKEN
            if _AUTH_TOKEN is not None:
                _AUTH_TOKEN = None

            for key, value in raw_headers:
                if key.lower() == b"authorization":
                    _AUTH_TOKEN = value.decode("latin1")
                    break

        await self.app(scope, receive, send)
