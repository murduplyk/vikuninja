from uuid import uuid4

import pytest
from fastmcp import Client

from src.mcp_server import mcp
from src.models.models import Project, Task

@pytest.mark.asyncio
async def test_tools_registry_has_expected_entries():
    async with Client(mcp) as client:
        tools = await client.list_tools()
    tool_names = {tool.name for tool in tools}
    assert len(tool_names) == 15
    assert {
        "tool_list_projects",
        "tool_create_project",
        "tool_get_project",
        "tool_update_project",
        "tool_delete_project",
        "tool_list_projects_tasks",
        "tool_get_task",
        "tool_create_task",
        "tool_update_task",
        "tool_delete_task",
        "tool_list_task_comments",
        "tool_get_task_comment",
        "tool_create_task_comment",
        "tool_update_task_comment",
        "tool_delete_task_comment",
    } == tool_names


@pytest.mark.asyncio
async def test_project_crud_roundtrip():
    project_title = "integration"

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


@pytest.mark.asyncio
async def test_project_pagination_and_search_edge_cases():
    seeded_title = f"search-seed-{uuid4().hex[:8]}"
    seeded_id = None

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
    async with Client(mcp) as client:
        if seeded_id is not None:
            await client.call_tool("tool_delete_project", {"project_id": seeded_id})


@pytest.mark.asyncio
async def test_task_crud_roundtrip_and_list_edges():


    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "tool_create_project",
            {"project": {"title": f"task-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id
        assert project_id is not None

        created_task = await client.call_tool(
            "tool_create_task",
            {"project_id": project_id, "task": {"title": f"task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id
        assert task_id is not None

        fetched_task = await client.call_tool("tool_get_task", {"task_id": task_id})
        fetched = Task.model_validate(fetched_task.data)
        assert fetched.id == task_id

        updated_task = await client.call_tool(
            "tool_update_task",
            {"task_id": task_id, "task": {"title": f"updated-{uuid4().hex[:8]}", "priority": 5}},
        )
        updated = Task.model_validate(updated_task.data)
        assert updated.priority == 5

        first_page = await client.call_tool(
            "tool_list_projects_tasks",
            {"project_id": project_id, "search": {"page": 1}},
        )
        second_page = await client.call_tool(
            "tool_list_projects_tasks",
            {"project_id": project_id, "search": {"page": 2}},
        )
        assert isinstance(first_page.data["items"], list)
        assert isinstance(second_page.data["items"], list)
        assert first_page.data["total_pages"] is None or first_page.data["total_pages"] >= 0
        assert second_page.data["total_pages"] is None or second_page.data["total_pages"] >= 0

        deleted_task = await client.call_tool("tool_delete_task", {"task_id": task_id})
        assert deleted_task.data.get("message") == "Successfully deleted."

        deleted_again = await client.call_tool("tool_delete_task", {"task_id": task_id})
        assert deleted_again.data.get("code")

    async with Client(mcp) as client:
        if project_id is not None:
            await client.call_tool("tool_delete_project", {"project_id": project_id})


@pytest.mark.asyncio
async def test_get_project_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool("tool_get_project", {"project_id": 999_999_999})
    assert result.data["message"] == "This project does not exist."
    assert result.data["code"] == 404

@pytest.mark.asyncio
async def test_get_task_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool("tool_get_task", {"task_id": 999_999_999})
    assert result.data["message"] == "This task does not exist"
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

@pytest.mark.asyncio
async def test_update_task_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "tool_update_task",
            {"task_id": 999_999_999, "task": {"title": "should-not-exist"}},
        )
    assert result.data["message"] == "This task does not exist"
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_create_task_invalid_project_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "tool_create_task",
            {"project_id": 999_999_999, "task": {"title": "should-fail"}},
        )
    assert result.data["message"] == "This project does not exist."
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_get_task_comment_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "tool_get_task_comment",
            {"task_id": 999_999_999, "comment_id": 999_999_999},
        )
    assert result.data["code"] == 404
