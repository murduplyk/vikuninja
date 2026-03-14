import asyncio

import uvicorn
from starlette.middleware import Middleware
from dotenv import load_dotenv

load_dotenv()
from api.auth import api_app
from agent.agent import a2a_app
from agent.a2a_middleware import ApiKeyHeaderMiddleware
from mcp_server import mcp

async def main():
    mcp_task = asyncio.create_task(
        mcp.run_async(
            transport="streamable-http",
            port=8001,
            middleware=[Middleware(ApiKeyHeaderMiddleware)],
        )
    )

    a2a_config = uvicorn.Config(a2a_app, host="0.0.0.0", port=8002)
    a2a_server = uvicorn.Server(a2a_config)
    a2a_task = asyncio.create_task(a2a_server.serve())

    api_config = uvicorn.Config(api_app, host="0.0.0.0", port=8003, lifespan="on")
    api_serve = uvicorn.Server(api_config)
    api_task = asyncio.create_task(api_serve.serve())

    await asyncio.gather(mcp_task, a2a_task, api_task, return_exceptions=True)

if __name__ == "__main__":
    asyncio.run(main())
    # asyncio.run(mcp.run_async(transport="streamable-http", port=8001))
