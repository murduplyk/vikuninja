from __future__ import annotations

from typing import Dict

from src.request_context import get_api_key


def mcp_header_provider(_: object) -> Dict[str, str]:
    api_key = get_api_key()
    if not api_key:
        return {}
    return {"X-API-Key": api_key}
