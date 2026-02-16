from uuid import uuid4

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.mcp_server import mcp
from src.models.models import Project, Task


async def _safe_delete_task(client: Client, task_id: int | None) -> None:
    if task_id is None:
        return
    await client.call_tool("tool_delete_task", {"task_id": task_id})


async def _safe_delete_project(client: Client, project_id: int | None) -> None:
    if project_id is None:
        return
    await client.call_tool("tool_delete_project", {"project_id": project_id})


@pytest.mark.asyncio
async def test_task_partial_update_preserves_unset_fields():
    project_id = None
    task_id = None
    original_title = f"partial-title-{uuid4().hex[:8]}"
    original_description = "must stay after partial update"

    async with Client(mcp) as client:
        try:
            created_project = await client.call_tool(
                "tool_create_project",
                {"project": {"title": f"task-parent-{uuid4().hex[:8]}"}},
            )
            project = Project.model_validate(created_project.data)
            project_id = project.id

            created_task = await client.call_tool(
                "tool_create_task",
                {
                    "project_id": project_id,
                    "task": {"title": original_title, "description": original_description, "priority": 1},
                },
            )
            task = Task.model_validate(created_task.data)
            task_id = task.id

            updated_task = await client.call_tool(
                "tool_update_task",
                {"task_id": task_id, "task": {"priority": 5}},
            )
            updated = Task.model_validate(updated_task.data)

            assert updated.priority == 5
            assert updated.title == original_title
            assert updated.description == original_description
        finally:
            await _safe_delete_task(client, task_id)
            await _safe_delete_project(client, project_id)


@pytest.mark.asyncio
async def test_task_create_requires_title_field():
    project_id = None

    async with Client(mcp) as client:
        try:
            created_project = await client.call_tool(
                "tool_create_project",
                {"project": {"title": f"required-title-parent-{uuid4().hex[:8]}"}},
            )
            project = Project.model_validate(created_project.data)
            project_id = project.id

            with pytest.raises(ToolError, match="task.title"):
                await client.call_tool(
                    "tool_create_task",
                    {"project_id": project_id, "task": {"priority": 1}},
                )
        finally:
            await _safe_delete_project(client, project_id)


@pytest.mark.asyncio
async def test_list_project_tasks_supports_pagination():
    project_id = None
    task_ids: list[int] = []

    async with Client(mcp) as client:
        try:
            created_project = await client.call_tool(
                "tool_create_project",
                {"project": {"title": f"paginate-parent-{uuid4().hex[:8]}"}},
            )
            project = Project.model_validate(created_project.data)
            project_id = project.id

            for index in range(2):
                created_task = await client.call_tool(
                    "tool_create_task",
                    {
                        "project_id": project_id,
                        "task": {"title": f"paginate-task-{index}-{uuid4().hex[:8]}"},
                    },
                )
                task = Task.model_validate(created_task.data)
                task_ids.append(task.id)

            page_1 = await client.call_tool(
                "tool_list_projects_tasks",
                {
                    "project_id": project_id,
                    "search": {"per_page": 1, "page": 1},
                },
            )
            page_2 = await client.call_tool(
                "tool_list_projects_tasks",
                {
                    "project_id": project_id,
                    "search": {"per_page": 1, "page": 2},
                },
            )

            assert isinstance(page_1.data, list)
            assert isinstance(page_2.data, list)
            first_id = page_1.data[0]["id"]
            second_id = page_2.data[0]["id"]
            assert len(page_1.data) == 1
            assert len(page_2.data) == 1
            assert first_id != second_id
            assert {first_id, second_id}.issubset(set(task_ids))
        finally:
            for task_id in task_ids:
                await _safe_delete_task(client, task_id)
            await _safe_delete_project(client, project_id)


@pytest.mark.asyncio
async def test_list_project_tasks_invalid_project_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "tool_list_projects_tasks",
            {"project_id": 999_999_999},
        )
    assert response.data["code"] == 404
    assert "project does not exist" in response.data["message"].lower()
