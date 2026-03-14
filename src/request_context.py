from __future__ import annotations

from contextvars import ContextVar, Token

_api_key_ctx: ContextVar[str | None] = ContextVar("api_key", default=None)


def set_api_key(value: str | None) -> Token[str | None]:
    return _api_key_ctx.set(value)


def reset_api_key(token: Token[str | None]) -> None:
    _api_key_ctx.reset(token)


def get_api_key() -> str | None:
    return _api_key_ctx.get()
