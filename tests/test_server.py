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
        "list_projects",
        "create_project",
        "get_project",
        "update_project",
        "delete_project",
        "list_project_tasks",
        "get_task",
        "create_task",
        "update_task",
        "delete_task",
        "list_task_comments",
        "get_task_comment",
        "create_task_comment",
        "update_task_comment",
        "delete_task_comment",
        "list_users_labels",
        "get_label",
        "create_label",
        "update_label",
        "delete_label",
        "add_label_to_task",
        "remove_label_from_task",
    } == tool_names
