import os

from dotenv import load_dotenv
from fastmcp import FastMCP

from src.tools import ClientVikuninja

load_dotenv()

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN")

mcp = FastMCP(name="Vikuninja")
vikuninja = ClientVikuninja(VIKUNJA_URL, VIKUNJA_TOKEN)

mcp.tool(vikuninja.list_users)
# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    mcp.run_async(host="0.0.0.0", port=8000)

