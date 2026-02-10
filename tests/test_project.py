import pytest
from fastmcp import Client

from src.mcp_server import mcp
from src.models.models import ProjectIn, Project


@pytest.mark.asyncio
async def test_list_tools():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        assert len(tools) == 5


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


@pytest.mark.asyncio
async def test_create_project():
    title = "mpc_created"
    async with Client(mcp) as client:
        tool_response = await client.call_tool("tool_create_project", {"project": {"title": title}})
        project = Project.model_validate(tool_response.data)
        assert project.title == title


@pytest.mark.asyncio
async def test_get_project():
    project_id = 1
    async with Client(mcp) as client:
        tool_response = await client.call_tool("tool_get_project", {"project_id": project_id})
        project = Project.model_validate(tool_response.data)

        assert project.id == project_id


@pytest.mark.asyncio
async def test_update_project():
    project_id = 3
    new_data = ProjectIn(title="mpc_updated", description="mpc_updated description", hex_color="ff0000",
                         parent_project_id=4)
    async with Client(mcp) as client:
        client_response = await client.call_tool("tool_update_project",
                                                 {"project_id": project_id, "project": new_data.model_dump()})
    assert client_response.data["title"] == new_data.title
    assert client_response.data["description"] == new_data.description
    assert client_response.data["hex_color"] == new_data.hex_color
    assert client_response.data["parent_project_id"] == new_data.parent_project_id


@pytest.mark.asyncio
async def test_delete_project():
    project_id = 12
    async with Client(mcp) as client:
        client_response = await client.call_tool("tool_delete_project", {"project_id": project_id})
    assert client_response.data.get("message") == "Successfully deleted."
