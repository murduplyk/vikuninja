from uuid import uuid4

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.mcp_server import mcp
from src.models.models import Label, Project, Task


@pytest.mark.asyncio
async def test_label_crud_roundtrip():
    original_title = f"label-{uuid4().hex[:8]}"
    original_description = "kept-on-partial-update"
    original_color = "#00AA00"

    async with Client(mcp) as client:
        created = await client.call_tool(
            "create_label",
            {
                "label": {
                    "title": original_title,
                    "description": original_description,
                    "hex_color": original_color,
                }
            },
        )
        created_label = Label.model_validate(created.data)
        label_id = created_label.id
        assert label_id is not None

        fetched = await client.call_tool("get_label", {"label_id": label_id})
        fetched_label = Label.model_validate(fetched.data)
        assert fetched_label.title == original_title

        assert fetched_label.description == original_description
        assert fetched_label.hex_color is not None
        assert fetched_label.hex_color.lstrip("#").upper() == original_color.lstrip("#").upper()

        updated_title = f"{original_title}-updated"
        updated_description = "updated-description"
        updated = await client.call_tool(
            "update_label",
            {
                "label_id": label_id,
                "label": {
                    "id": label_id,
                    "title": updated_title,
                    "description": updated_description,
                },
            },
        )
        updated_label = Label.model_validate(updated.data)
        assert updated_label.id == label_id
        assert updated_label.title == updated_title
        assert updated_label.description == updated_description

        fetched_after_update = await client.call_tool("get_label", {"label_id": label_id})
        fetched_updated_label = Label.model_validate(fetched_after_update.data)
        assert fetched_updated_label.title == updated_title
        assert fetched_updated_label.description == updated_description

        deleted = await client.call_tool("delete_label", {"label_id": label_id})
        assert deleted.data.get("message") == "Successfully deleted."

        missing = await client.call_tool("get_label", {"label_id": label_id})
        assert missing.data["code"] == 403
        assert missing.data["message"] == "You don't have the permission to see this"


@pytest.mark.asyncio
async def test_list_labels_supports_search_and_pagination():
    label_title = f"search-label-{uuid4().hex[:8]}"

    async with Client(mcp) as client:
        created = await client.call_tool(
            "create_label",
            {"label": {"title": label_title, "hex_color": "#3366FF"}},
        )
        label = Label.model_validate(created.data)
        label_id = label.id

        listed = await client.call_tool(
            "list_users_labels",
            {"search": {"s": label_title, "page": 1}},
        )
        assert isinstance(listed.data["items"], list)
        assert listed.data["total_pages"] is None or listed.data["total_pages"] >= 1
        returned_ids = {item["id"] for item in listed.data["items"]}
        assert label_id in returned_ids


@pytest.mark.asyncio
async def test_get_label_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool("get_label", {"label_id": 999_999_999})
    assert result.data["code"] == 403
    assert result.data["message"] == "You don't have the permission to see this"


@pytest.mark.asyncio
async def test_create_label_requires_hex_color_field():
    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="label.hex_color"):
            await client.call_tool(
                "create_label",
                {"label": {"title": f"missing-color-{uuid4().hex[:8]}"}},
            )


@pytest.mark.asyncio
async def test_update_label_not_found_returns_http_error():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "update_label",
            {"label_id": 999_999_999, "label": {"title": "does-not-exist"}},
        )
    assert result.data["code"] == 403
    assert result.data["message"] == "You don't have the permission to see this"


@pytest.mark.asyncio
async def test_add_label_task_missing_task_returns_http_error():
    async with Client(mcp) as client:
        created_label = await client.call_tool(
            "create_label",
            {"label": {"title": f"label-link-{uuid4().hex[:8]}", "hex_color": "#FF6600"}},
        )
        label = Label.model_validate(created_label.data)
        result = await client.call_tool(
            "add_label_to_task",
            {"task_id": 999_999_999, "label_id": label.id},
        )
    assert result.data["code"] == 404
    assert result.data["message"] == "This task does not exist"


@pytest.mark.asyncio
async def test_add_label_task_existing_task_returns_relation_payload():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"label-link-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)

        created_task = await client.call_tool(
            "create_task",
            {"project_id": project.id, "task": {"title": f"label-link-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        created_label = await client.call_tool(
            "create_label",
            {"label": {"title": f"label-link-{uuid4().hex[:8]}", "hex_color": "#22AA55"}},
        )
        label = Label.model_validate(created_label.data)
        result = await client.call_tool(
            "add_label_to_task",
            {"task_id": task.id, "label_id": label.id},
        )
    assert isinstance(result.data, dict)
    assert result.data["label_id"] == label.id
    assert isinstance(result.data["created"], str)


@pytest.mark.asyncio
async def test_remove_label_task_missing_task_returns_http_error():
    async with Client(mcp) as client:
        created_label = await client.call_tool(
            "create_label",
            {"label": {"title": f"label-unlink-{uuid4().hex[:8]}", "hex_color": "#DD5500"}},
        )
        label = Label.model_validate(created_label.data)
        result = await client.call_tool(
            "remove_label_from_task",
            {"task_id": 999_999_999, "label_id": label.id},
        )
    assert result.data["code"] == 404
    assert "task" in result.data["message"].lower()


@pytest.mark.asyncio
async def test_remove_label_task_existing_task_succeeds():
    async with Client(mcp) as client:
        created_project = await client.call_tool(
            "create_project",
            {"project": {"title": f"label-unlink-parent-{uuid4().hex[:8]}"}},
        )
        project = Project.model_validate(created_project.data)
        created_task = await client.call_tool(
            "create_task",
            {"project_id": project.id, "task": {"title": f"label-unlink-task-{uuid4().hex[:8]}"}},
        )
        task = Task.model_validate(created_task.data)
        created_label = await client.call_tool(
            "create_label",
            {"label": {"title": f"label-unlink-{uuid4().hex[:8]}", "hex_color": "#1188DD"}},
        )
        label = Label.model_validate(created_label.data)
        added = await client.call_tool(
            "add_label_to_task",
            {"task_id": task.id, "label_id": label.id},
        )
        assert added.data["label_id"] == label.id
        result = await client.call_tool(
            "remove_label_from_task",
            {"task_id": task.id, "label_id": label.id},
        )
    assert result.data.get("message") in {
        "Successfully deleted.",
        "The label was successfully removed.",
    }
