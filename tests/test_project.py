from uuid import uuid4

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
        (SearchProjects(s="", page=1, is_archived=False, expand=None), 6),
        (SearchProjects(s="search_me", page=1, is_archived=False, expand=None), 2),
        (SearchProjects(s="", page=1, is_archived=True, expand=None), 7),
        (SearchProjects(s="", page=2, is_archived=False, expand=None), 1),
        (SearchProjects(s="", page=1, is_archived=False, expand="permissions"), 6),
        (SearchProjects(s=None, page=1, is_archived=False, expand=None), 6),
    ],
)
@pytest.mark.asyncio
async def test_list_projects_len(search: SearchProjects, result):
    project_list = await list_projects(search)

    assert len(project_list.items) == result
    assert project_list.total_pages is None or project_list.total_pages >= 0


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


@pytest.mark.asyncio
async def test_project_crud_roundtrip():
    project_title = f"integration-{uuid4().hex[:8]}"

    async with Client(mcp) as client:
        created = await client.call_tool(
            "tool_create_project",
            {"project": {"title": project_title, "description": "integration description"}},
        )
        created_project = Project.model_validate(created.data)
        project_id = created_project.id
        assert project_id is not None

        fetched = await client.call_tool("tool_get_project", {"project_id": project_id})
        fetched_project = Project.model_validate(fetched.data)
        assert fetched_project.title == project_title

        updated_title = f"{project_title}-updated"
        updated = await client.call_tool(
            "tool_update_project",
            {"project_id": project_id, "project": {"title": updated_title}},
        )
        updated_project = Project.model_validate(updated.data)
        assert updated_project.title == updated_title


@pytest.mark.asyncio
async def test_project_pagination_and_search_edge_cases():
    seeded_title = f"search-seed-{uuid4().hex[:8]}"

    async with Client(mcp) as client:
        seeded = await client.call_tool(
            "tool_create_project",
            {"project": {"title": seeded_title}},
        )
        seeded_project = Project.model_validate(seeded.data)
        seeded_id = seeded_project.id

        search_response = await client.call_tool(
            "tool_list_projects",
            {"search": {"s": seeded_title, "page": 1}},
        )
        matched_ids = {item.get("id") for item in search_response.data["items"]}
        assert seeded_id in matched_ids
        assert search_response.data["total_pages"] is None or search_response.data["total_pages"] >= 1

        expand_response = await client.call_tool(
            "tool_list_projects",
            {"search": {"expand": ["permissions"]}},
        )
        assert isinstance(expand_response.data["items"], list)
        assert expand_response.data["total_pages"] is None or expand_response.data["total_pages"] >= 1


@pytest.mark.asyncio
async def test_get_project_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool("tool_get_project", {"project_id": 999_999_999})
    assert result.data["message"] == "This project does not exist."
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_update_project_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "tool_update_project",
            {"project_id": 999_999_999, "project": {"title": "should-not-exist"}},
        )
    assert result.data["message"] == "This project does not exist."
    assert result.data["code"] == 404
