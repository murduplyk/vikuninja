import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from httpx import AsyncClient, Response, HTTPStatusError

from src.models.web import HTTPError

load_dotenv()

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN")

@asynccontextmanager
async def vikunja_client():
    async with AsyncClient(
        base_url=VIKUNJA_URL,
        headers={"Authorization": f"Bearer {VIKUNJA_TOKEN}"},
    ) as client:
        yield client

def handle_response(r: Response) -> dict | list | HTTPError:
    # api_response = APIResponse()
    try:
        r.raise_for_status()
    except HTTPStatusError:
        # api_response.code = r.status_code
        return HTTPError(code=r.status_code, message=r.json().get("message"))
    # total_pages = r.headers.get("X-Pagination-Total-Pages")
    # if total_pages:
    #     return r.json().update(total_pages=int(total_pages))
    # TODO: make model for responses with ok status, pagination and data. i can't return other type than model of returning data, because fastmcp will not
    return r.json()
