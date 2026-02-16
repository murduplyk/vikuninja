import os
from contextlib import asynccontextmanager
from typing import Any

from dotenv import load_dotenv
from httpx import AsyncClient, Response, HTTPStatusError

from src.models.web import HTTPError, PaginatedResponse

load_dotenv()

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN")
_max_items_per_page: int | None = None

@asynccontextmanager
async def vikunja_client():
    async with AsyncClient(
        base_url=VIKUNJA_URL,
        headers={"Authorization": f"Bearer {VIKUNJA_TOKEN}"},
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


def handle_response(r: Response) -> dict | list | HTTPError | PaginatedResponse[Any]:
    try:
        r.raise_for_status()
    except HTTPStatusError:
        return HTTPError(code=r.status_code, message=r.json().get("message"))

    response_data = r.json()
    total_pages_header = r.headers.get("x-pagination-total-pages")
    if total_pages_header is not None:
        total_pages = int(total_pages_header)
        return PaginatedResponse[Any](items=response_data, total_pages=total_pages)

    return response_data
