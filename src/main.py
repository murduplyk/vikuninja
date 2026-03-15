import asyncio

import uvicorn
from dotenv import load_dotenv

load_dotenv()
from agent.agent import a2a_with_middleware
from api.auth import api_app
from mcp_server import mcp


async def main():
    mcp_task = asyncio.create_task(
        mcp.run_async(
            transport="streamable-http",
            port=8001,
        )
    )

    a2a_config = uvicorn.Config(
        a2a_with_middleware,
        host="0.0.0.0",
        port=8002,
    )
    a2a_server = uvicorn.Server(a2a_config)
    a2a_task = asyncio.create_task(a2a_server.serve())

    api_config = uvicorn.Config(api_app, host="0.0.0.0", port=8003, lifespan="on")
    api_serve = uvicorn.Server(api_config)
    api_task = asyncio.create_task(api_serve.serve())

    await asyncio.gather(mcp_task, a2a_task, api_task, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())
    # asyncio.run(mcp.run_async(transport="streamable-http", port=8001))
