import asyncio

import fastmcp
from dotenv import load_dotenv

from src.api.labels import list_users_labels, get_label, create_label, update_label, delete_label, add_label_task, \
    remove_label_task
from src.api.projects import get_project, list_projects, create_project, update_project, delete_project
from src.api.tasks import get_task, list_project_tasks, create_task, update_task, delete_task
from src.api.task_comments import (
    list_task_comments,
    get_task_comment,
    create_task_comment,
    update_task_comment,
    delete_task_comment,
)

mcp = fastmcp.FastMCP(name="vikuninja")

load_dotenv()
# projects
mcp.tool(list_projects, name="tool_list_projects")
mcp.tool(create_project, name="tool_create_project")
mcp.tool(get_project, name="tool_get_project")
mcp.tool(update_project, name="tool_update_project")
mcp.tool(delete_project, name="tool_delete_project")
# tasks
mcp.tool(list_project_tasks, name="tool_list_projects_tasks")
mcp.tool(get_task, name="tool_get_task")
mcp.tool(create_task, name="tool_create_task")
mcp.tool(update_task, name="tool_update_task")
mcp.tool(delete_task, name="tool_delete_task")
# task comments
mcp.tool(list_task_comments, name="tool_list_task_comments")
mcp.tool(get_task_comment, name="tool_get_task_comment")
mcp.tool(create_task_comment, name="tool_create_task_comment")
mcp.tool(update_task_comment, name="tool_update_task_comment")
mcp.tool(delete_task_comment, name="tool_delete_task_comment")
# task labels
mcp.tool(list_users_labels, name="tool_list_labels")
mcp.tool(get_label, name="tool_get_label")
mcp.tool(create_label, name="tool_create_label")
mcp.tool(update_label, name="tool_update_label")
mcp.tool(delete_label, name="tool_delete_label")
mcp.tool(add_label_task, name="tool_add_label_task")
mcp.tool(remove_label_task, name="tool_remove_label_task")
