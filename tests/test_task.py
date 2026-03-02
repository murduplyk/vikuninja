from uuid import uuid4

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.servers.mcp_server import mcp
from src.models.models import Project, Task, TaskComment


@pytest.mark.asyncio
async def test_task_partial_update_preserves_unset_fields():
    original_title = f"partial-title-{uuid4().hex[:8]}"
    original_description = "must stay after partial update"

    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"task-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {
                "project_id": project_id,
                "task": {"title": original_title, "description": original_description, "priority": 1},
            },
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id

        updated_task = await client.call_tool(
            "update_task",
            {"task_id": task_id, "task": {"priority": 5}},
        )
        updated = Task.model_validate(updated_task.data)

        assert updated.priority == 5
        assert updated.title == original_title
        assert updated.description == original_description


@pytest.mark.asyncio
async def test_task_create_requires_title_field():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"required-title-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        with pytest.raises(ToolError, match="task.title"):
            await client.call_tool(
                "create_task",
                {"project_id": project_id, "task": {"priority": 1}},
            )


@pytest.mark.asyncio
async def test_list_project_tasks_supports_pagination():
    search_token = f"paginate-{uuid4().hex[:8]}"
    task_ids: list[int] = []

    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"paginate-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        for index in range(2):
            created_task = await client.call_tool(
                "create_task",
                {
                    "project_id": project_id,
                    "task": {"title": f"{search_token}-{index}"},
                },
            )
            task = Task.model_validate(created_task.data)
            task_ids.append(task.id)

        page_1 = await client.call_tool(
            "list_project_tasks",
            {
                "project_id": project_id,
                "search": {"s": search_token, "page": 1},
            },
        )
        assert isinstance(page_1.data["items"], list)
        assert page_1.data["total_pages"] is None or page_1.data["total_pages"] >= 1
        first_page_ids = {item["id"] for item in page_1.data["items"]}
        assert set(task_ids).issubset(first_page_ids)


@pytest.mark.asyncio
async def test_list_tasks_supports_search_and_includes_created_task():
    search_token = f"global-task-{uuid4().hex[:8]}"

    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"global-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {
                "project_id": project_id,
                "task": {"title": search_token},
            },
        )
        task = Task.model_validate(created_task.data)

        listed_tasks = await client.call_tool(
            "list_tasks",
            {"search": {"s": search_token, "page": 1}},
        )
        assert isinstance(listed_tasks.data["items"], list)
        listed_task_ids = {item["id"] for item in listed_tasks.data["items"]}
        assert task.id in listed_task_ids


@pytest.mark.asyncio
async def test_list_project_tasks_invalid_project_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "list_project_tasks",
            {"project_id": 999_999_999},
        )
    assert response.data["code"] == 404
    assert "project does not exist" in response.data["message"].lower()


@pytest.mark.asyncio
async def test_task_crud_roundtrip_and_list_edges():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"task-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id
        assert project_id is not None

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project_id, "task": {"title": f"task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id
        assert task_id is not None

        fetched_task = await client.call_tool("get_task", {"task_id": task_id})
        fetched = Task.model_validate(fetched_task.data)
        assert fetched.id == task_id

        updated_task = await client.call_tool(
            "update_task",
            {"task_id": task_id, "task": {"title": f"updated-{uuid4().hex[:8]}", "priority": 5}},
        )
        updated = Task.model_validate(updated_task.data)
        assert updated.priority == 5

        first_page = await client.call_tool(
            "list_project_tasks",
            {"project_id": project_id, "search": {"page": 1}},
        )
        assert isinstance(first_page.data["items"], list)
        assert first_page.data["total_pages"] is None or first_page.data["total_pages"] >= 1

        deleted_task = await client.call_tool("delete_task", {"task_id": task_id})
        assert deleted_task.data.get("message") == "Successfully deleted."

        missing_task = await client.call_tool("get_task", {"task_id": task_id})
        assert missing_task.data["code"] == 404


@pytest.mark.asyncio
async def test_get_task_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool("get_task", {"task_id": 999_999_999})
    assert result.data["message"] == "This task does not exist"
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_update_task_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "update_task",
            {"task_id": 999_999_999, "task": {"title": "should-not-exist"}},
        )
    assert result.data["message"] == "This task does not exist"
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_create_task_invalid_project_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "create_task",
            {"project_id": 999_999_999, "task": {"title": "should-fail"}},
        )
    assert result.data["message"] == "This project does not exist."
    assert result.data["code"] == 404


@pytest.mark.asyncio
async def test_task_comment_crud_roundtrip():
    original_comment = f"comment-{uuid4().hex[:8]}"
    updated_comment = f"comment-updated-{uuid4().hex[:8]}"

    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"comment-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project_id, "task": {"title": f"comment-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id

        created_comment = await client.call_tool(
            "create_comment",
            {"task_id": task_id, "comment": {"comment": original_comment}},
        )
        comment = TaskComment.model_validate(created_comment.data)
        comment_id = comment.id
        assert comment.comment == original_comment

        list_response = await client.call_tool(
            "list_comments",
            {"task_id": task_id},
        )
        assert isinstance(list_response.data["items"], list)
        assert list_response.data["total_pages"] >= 0
        listed_comment_ids = {item["id"] for item in list_response.data["items"]}
        assert comment_id in listed_comment_ids

        fetched_comment = await client.call_tool(
            "get_comment",
            {"task_id": task_id, "comment_id": comment_id},
        )
        fetched = TaskComment.model_validate(fetched_comment.data)
        assert fetched.comment == original_comment

        updated_comment_response = await client.call_tool(
            "update_comment",
            {"task_id": task_id, "comment_id": comment_id, "comment": {"comment": updated_comment}},
        )
        updated = TaskComment.model_validate(updated_comment_response.data)
        assert updated.comment == updated_comment

        deleted_comment = await client.call_tool(
            "delete_comment",
            {"task_id": task_id, "comment_id": comment_id},
        )
        assert deleted_comment.data.get("message") == "Successfully deleted."


@pytest.mark.asyncio
async def test_create_comment_requires_comment_field():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"comment-required-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project_id, "task": {"title": f"comment-required-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id

        with pytest.raises(ToolError, match="comment.comment"):
            await client.call_tool(
                "create_comment",
                {"task_id": task_id, "comment": {}},
            )


@pytest.mark.asyncio
async def test_list_comments_invalid_task_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "list_comments",
            {"task_id": 999_999_999},
        )
    assert response.data["code"] == 404
    assert "task" in response.data["message"].lower()


@pytest.mark.asyncio
async def test_list_comments_empty_for_new_task():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"comment-empty-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project_id, "task": {"title": f"comment-empty-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id

        response = await client.call_tool(
            "list_comments",
            {"task_id": task_id},
        )
        assert isinstance(response.data["items"], list)
        assert response.data["items"] == []
        assert response.data["total_pages"] >= 0


@pytest.mark.asyncio
async def test_create_comment_invalid_task_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "create_comment",
            {"task_id": 999_999_999, "comment": {"comment": "should-fail"}},
        )
    assert response.data["code"] == 404
    assert "task" in response.data["message"].lower()


@pytest.mark.asyncio
async def test_update_comment_not_found_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "update_comment",
            {
                "task_id": 999_999_999,
                "comment_id": 999_999_999,
                "comment": {"comment": "should-not-exist"},
            },
        )
    assert response.data["code"] == 404
    assert "task" in response.data["message"].lower() or "comment" in response.data["message"].lower()


@pytest.mark.asyncio
async def test_delete_comment_not_found_returns_http_error():
    async with Client(mcp) as client:
        response = await client.call_tool(
            "delete_comment",
            {"task_id": 999_999_999, "comment_id": 999_999_999},
        )
    assert response.data["code"] == 404
    assert "task" in response.data["message"].lower() or "comment" in response.data["message"].lower()


@pytest.mark.asyncio
async def test_get_comment_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "get_comment",
            {"task_id": 999_999_999, "comment_id": 999_999_999},
        )
    assert result.data["code"] == 404
    assert "task" in result.data["message"].lower() or "comment" in result.data["message"].lower()


@pytest.mark.asyncio
async def test_get_comment_after_delete_returns_not_found():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"comment-delete-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        project_id = project.id

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project_id, "task": {"title": f"comment-delete-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        task_id = task.id

        created_comment = await client.call_tool(
            "create_comment",
            {"task_id": task_id, "comment": {"comment": f"delete-me-{uuid4().hex[:8]}"}},
        )
        comment = TaskComment.model_validate(created_comment.data)
        comment_id = comment.id

        deleted_comment = await client.call_tool(
            "delete_comment",
            {"task_id": task_id, "comment_id": comment_id},
        )
        assert deleted_comment.data.get("message") == "Successfully deleted."

        missing_comment = await client.call_tool(
            "get_comment",
            {"task_id": task_id, "comment_id": comment.id},
        )
        assert missing_comment.data["code"] == 404
