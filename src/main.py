import asyncio

from src.mcp_server import mcp

# Press the green button in the gutter to run the script.
if __name__ == "__main__":
    asyncio.run(mcp.run_async(transport="streamable-http", port=8001))
