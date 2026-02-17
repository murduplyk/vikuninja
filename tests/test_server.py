import pytest
from fastmcp import Client

from src.mcp_server import mcp


@pytest.mark.asyncio
async def test_tools_registry_has_expected_entries():
    async with Client(mcp) as client:
        tools = await client.list_tools()
    tool_names = {tool.name for tool in tools}
    assert len(tool_names) == 22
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
        "tool_list_labels",
        "tool_get_label",
        "tool_create_label",
        "tool_update_label",
        "tool_delete_label",
        "tool_add_label_task",
        "tool_remove_label_task",
    } == tool_names
