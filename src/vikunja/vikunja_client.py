import os
from contextlib import asynccontextmanager

from httpx import AsyncClient, Response, HTTPStatusError

from src.models.web import HTTPError, PaginatedResponse
from src.request_context import get_api_key

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN")
_max_items_per_page: int | None = None

def _resolve_token(vikunja_token: str | None) -> str | None:
    return vikunja_token or get_api_key() or VIKUNJA_TOKEN


@asynccontextmanager
async def vikunja_client(vikunja_token: str | None = None):
    token = _resolve_token(vikunja_token)
    headers = {"Authorization": f"Bearer {token}"} if token else None
    if headers:
        async with AsyncClient(
            base_url=VIKUNJA_URL,
            headers=headers,
        ) as client:
            yield client
    else:
        async with AsyncClient(
            base_url=VIKUNJA_URL,
        ) as client:
            yield client

async def get_max_items_per_page() -> int:
    global _max_items_per_page
    if _max_items_per_page is not None:
        return _max_items_per_page

    fallback = 50
    try:
        async with vikunja_client() as client:
            r = await client.get("/info")
            r.raise_for_status()
            configured = r.json().get("max_items_per_page")
            if isinstance(configured, int) and configured > 0:
                _max_items_per_page = configured
            else:
                _max_items_per_page = fallback
    except Exception:
        _max_items_per_page = fallback

    return _max_items_per_page


def handle_response[T](r: Response, model: T | None = None) -> HTTPError | PaginatedResponse[T]:
    try:
        r.raise_for_status()
    except HTTPStatusError:
        return HTTPError(code=r.status_code, message=r.json().get("message"))

    response_data = r.json()
    if model is None:
        return response_data

    if isinstance(response_data, list):
        total_pages_header = r.headers.get("x-pagination-total-pages")
        response_data = [model.model_validate(record) for record in response_data]
        if total_pages_header is not None:
            total_pages = int(total_pages_header)
            return PaginatedResponse(items=response_data, total_pages=total_pages)
    else:
        response_data = model.model_validate(response_data)

    return response_data
