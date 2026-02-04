import os

from dotenv import load_dotenv
from fastmcp import FastMCP
# import httpx
#
# _httpx_session: httpx.AsyncClient | None = None
#
# def get_httpx_session() -> httpx.AsyncClient:
#     global _httpx_session
#     if _httpx_session is None:
#         _httpx_session = httpx.AsyncClient(
#             base_url=VIKUNJA_URL,
#             headers={"Authorization": f"Bearer {API_TOKEN}"},
#         )
#     return _httpx_session
#
#
#
#
#
# if __name__ == "__main__":
