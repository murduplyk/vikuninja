import pytest
from fastmcp import Client
from fastmcp.client import FastMCPTransport
from rich import print

from src.mcp_server import mcp
# from tests.conftest import mcp_client, vikunja_container


@pytest.mark.usefixtures("token")

@pytest.mark.asyncio
async def test_list_tools():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        assert len(tools) == 10, "incorrect number of tools returned"

# @pytest.mark.usefixtures("token")

@pytest.mark.parametrize(
    "search, page, per_page, is_archived, expand, result",
    [
        ("", 1, 50, False, None, 2),
        ("search_me", 1, 50, False, None, 1),
        ("", 1, 1, False, None, 1),
        ("", 1, 50, True, None, 3),
        ("", 2, 50, False, None, 0),
        ("", 1, 50, False, "permissions", 2),
        (None, None, None, False, None, 2),
    ],
)
@pytest.mark.skip(reason="not implemented")
@pytest.mark.asyncio
async def test_list_projects_len(
    search: str,
    page: int,
    per_page: int,
    is_archived: bool,
    expand: str,
    result,
):
    async with Client(mcp) as client:
        project_list = await client.call_tool(
            "list_projects",
            {
                "search": search,
                "page": page,
                "per_page": per_page,
                "is_archived": is_archived,
                "expand": expand,
            },
        )
    assert len(project_list.data) == result






def test_get_project():
    pass


def test_update_project():
    pass


def test_delete_project():
    pass

@pytest.mark.asyncio
async def test_create_project():
    title = "mpc_created"
    async with Client(mcp) as client:
        project_data = await client.call_tool("create_project", {"project": {"title": title}})
        print(project_data)
