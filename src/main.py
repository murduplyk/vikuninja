import asyncio

from src.mcp_server import mcp

if __name__ == "__main__":
    asyncio.run(mcp.run_async(transport="streamable-http", port=8001))
