import pytest
from fastmcp import Client

from src.servers.mcp_server import mcp, TOOLS


@pytest.mark.asyncio
async def test_tools_registry_has_expected_entries():
    async with Client(mcp) as client:
        tools = await client.list_tools()
    tool_names = {tool.name for tool in tools}
    registered_tools = {tool.__name__ for tool in TOOLS}
    assert registered_tools == tool_names
