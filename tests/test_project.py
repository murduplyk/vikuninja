import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.api.projects import list_projects
from src.mcp_server import mcp
from src.models.models import Project, ProjectUpdate
from src.models.searches import SearchProjects


@pytest.mark.asyncio
async def test_list_tools():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        assert len(tools) == 15


@pytest.mark.parametrize(
    "search, result",
    [
        (SearchProjects(s="", page=1, per_page=50, is_archived=False, expand=None), 6),
        (SearchProjects(s="search_me", page=1, per_page=50, is_archived=False, expand=None), 2),
        (SearchProjects(s="", page=1, per_page=1, is_archived=False, expand=None), 2),
        (SearchProjects(s="", page=1, per_page=50, is_archived=True, expand=None), 7),
        (SearchProjects(s="", page=2, per_page=50, is_archived=False, expand=None), 1),
        (SearchProjects(s="", page=1, per_page=50, is_archived=False, expand="permissions"), 6),
        (SearchProjects(s=None, page=1, per_page=50, is_archived=False, expand=None), 6),
    ],
)
@pytest.mark.asyncio
async def test_list_projects_len(search: SearchProjects, result):
    project_list = await list_projects(search)

    assert len(project_list) == result


@pytest.mark.asyncio
async def test_create_project():
    title = "mpc_created"
    async with Client(mcp) as client:
        tool_response = await client.call_tool("tool_create_project", {"project": {"title": title}})
        project = Project.model_validate(tool_response.data)
        assert project.title == title


@pytest.mark.asyncio
async def test_create_project_requires_title():
    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="project.title"):
            await client.call_tool("tool_create_project", {"project": {"description": "missing-title"}})


@pytest.mark.asyncio
async def test_get_project():
    project_id = 1
    async with Client(mcp) as client:
        tool_response = await client.call_tool("tool_get_project", {"project_id": project_id})
        project = Project.model_validate(tool_response.data)

        assert project.id == project_id


@pytest.mark.asyncio
async def test_update_project():
    project_id = 5
    new_data = ProjectUpdate(title="mpc_updated", description="mpc_updated description", hex_color="ff0000",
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
    project_id = 6
    async with Client(mcp) as client:
        client_response = await client.call_tool("tool_delete_project", {"project_id": project_id})
    assert client_response.data.get("message") == "Successfully deleted."
