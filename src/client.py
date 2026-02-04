import os

from dotenv import load_dotenv
from fastmcp import FastMCP
import httpx

load_dotenv()
VIKUNJA_URL = os.getenv("VIKUNJA_URL")
API_TOKEN = os.getenv("VIKUNJA_API_TOKEN")

_httpx_session: httpx.AsyncClient | None = None

def get_httpx_session() -> httpx.AsyncClient:
    global _httpx_session
    if _httpx_session is None:
        _httpx_session = httpx.AsyncClient(
            base_url=VIKUNJA_URL,
            headers={"Authorization": f"Bearer {API_TOKEN}"},
        )
    return _httpx_session

mcp = FastMCP(name="Vikuninja")



if __name__ == "__main__":
    mcp.run_async(host="0.0.0.0", port=8000)
