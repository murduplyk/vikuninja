import asyncio

import fastmcp

from src.mcp_server import mcp


fastmcp.settings.host = "0.0.0.0"
fastmcp.settings.port = 8000
fastmcp.settings.debug = True

# Press the green button in the gutter to run the script.
if __name__ == "__main__":
    asyncio.run(mcp.run_async())
