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
    try:
        r.raise_for_status()
    except HTTPStatusError:
        return HTTPError(code=r.status_code, message=r.json().get("message"))
    return r.json()
