import asyncio
from dotenv import load_dotenv
load_dotenv()
import uvicorn
from src.agents.agent import a2a_app
from src.mcp_server import mcp

async def main():
    mcp_task = asyncio.create_task(
        mcp.run_async(transport="streamable-http", port=8001)
    )
    config = uvicorn.Config(a2a_app, host="0.0.0.0", port=8002)
    a2a_server = uvicorn.Server(config)
    a2a_task = asyncio.create_task(a2a_server.serve())

    await asyncio.gather(mcp_task, a2a_task, return_exceptions=True)

if __name__ == "__main__":
    asyncio.run(main())
    # asyncio.run(mcp.run_async(transport="streamable-http", port=8001))