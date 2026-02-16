from uuid import uuid4

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.mcp_server import mcp
from src.models.models import Project


@pytest.mark.asyncio
async def test_create_project_requires_title():
    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="project.title"):
            await client.call_tool("tool_create_project", {"project": {"description": "missing-title"}})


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

        deleted = await client.call_tool("tool_delete_project", {"project_id": project_id})
        assert deleted.data.get("message") == "Successfully deleted."

        missing = await client.call_tool("tool_get_project", {"project_id": project_id})
        assert missing.data["code"] == 404


@pytest.mark.asyncio
async def test_project_search_and_expand():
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
