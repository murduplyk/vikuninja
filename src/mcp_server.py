import asyncio

import fastmcp
from dotenv import load_dotenv

from src.api.labels import (
    list_users_labels,
    get_label,
    create_label,
    update_label,
    delete_label,
    add_task_label,
    remove_task_label,
)
from src.api.projects import get_project, list_projects, create_project, update_project, delete_project
from src.api.tasks import get_task, list_project_tasks, create_task, update_task, delete_task
from src.api.task_comments import (
    list_task_comments,
    get_task_comment,
    create_task_comment,
    update_task_comment,
    delete_task_comment,
)

mcp = fastmcp.FastMCP(
    name="vikuninja",
    instructions="""
    Always use MCP tools for any Vikunja data operation (read/create/update/delete).
    Never claim you cannot use tools if relevant tools are available.
    If required ids are missing, ask a short clarification question. Otherwise call tools directly.
    For multi-step requests, execute all required tool calls in one turn before replying.
    Do not stop after the first completed step if more requested steps remain.
    Do not ask for intermediate confirmations unless required input is missing.
    Do not send progress updates. Send one final response when all requested work is complete or when an error occurs.
    Only claim a step succeeded when its tool call returned a successful result.
    If any step fails, stop and report the exact tool error.
    Prefer names/titles in user-facing responses. Do not include numeric ids unless the user explicitly asks for ids.

    Process:
    1. If the request needs Vikunja data, call a tool.
    2. Keep calling tools until every requested step is done or an error occurs.
    3. Summarize completed steps using names/titles from tool outputs.
    4. On tool errors, explain the error and propose the next action.
    """
)

load_dotenv()
# projects
mcp.tool(
    list_projects,
    name="tool_list_projects",
    description="""
    Use this tool to list projects in the workspace. 
    Call it first when you need to find a project before reading, updating, or creating related tasks.
    """,
    meta={"resource": "project", "action": "list", "mutates": False},
)
mcp.tool(
    create_project,
    name="tool_create_project",
    description="""
    Use this tool to create a new project. 
    Provide the project object with the desired title and optional metadata 
    such as description, color, identifier, and parent project.
    """,
    meta={"resource": "project", "action": "create", "mutates": True},
)
mcp.tool(
    get_project,
    name="tool_get_project",
    description="""
    Use this tool to fetch one project by project_id. 
    Call it to review the current project state before applying updates or making decisions.
    """,
    meta={"resource": "project", "action": "get", "mutates": False},
)
mcp.tool(
    update_project,
    name="tool_update_project",
    description="""
    Use this tool to update an existing project by project_id. 
    Provide only fields that need to change, such as title, description, color, identifier, or parent project.
    """,
    meta={"resource": "project", "action": "update", "mutates": True},
)
mcp.tool(
    delete_project,
    name="tool_delete_project",
    description="""
    Use this tool to delete a project by project_id. 
    This removes the project from the workspace.
    """,
    meta={"resource": "project", "action": "delete", "mutates": True},
)
# tasks
mcp.tool(
    list_project_tasks,
    name="tool_list_projects_tasks",
    description="""
    Use this tool to list tasks in a specific project. 
    Provide project_id and optional search parameters to filter, sort, and page through tasks.
    """,
    meta={"resource": "task", "action": "list", "mutates": False},
)
mcp.tool(
    get_task,
    name="tool_get_task",
    description="""
    Use this tool to fetch one task by task_id. 
    Call it before updating a task or when the user asks for task details.
    """,
    meta={"resource": "task", "action": "get", "mutates": False},
)
mcp.tool(
    create_task,
    name="tool_create_task",
    description="""
    Use this tool to create a task in a project. 
    Provide project_id and a task object with required title plus optional fields 
    like description, dates, assignees, priority, reminders, and status.
    """,
    meta={"resource": "task", "action": "create", "mutates": True},
)
mcp.tool(
    update_task,
    name="tool_update_task",
    description="""
    Use this tool to update an existing task by task_id. 
    Provide a task patch with only fields that should change, 
    including: title, description, dates, assignees, priority, reminders, and completion state.
    """,
    meta={"resource": "task", "action": "update", "mutates": True},
)
mcp.tool(
    delete_task,
    name="tool_delete_task",
    description="""
    Use this tool to delete a task by task_id. 
    This removes the task from its project.
    """,
    meta={"resource": "task", "action": "delete", "mutates": True},
)
# task comments
mcp.tool(
    list_task_comments,
    name="tool_list_task_comments",
    description="""
    Use this tool to list comments for a task. 
    Provide task_id to review existing discussion before adding or updating comments.
    """,
    meta={"resource": "task_comment", "action": "list", "mutates": False},
)
mcp.tool(
    get_task_comment,
    name="tool_get_task_comment",
    description="""
    Use this tool to fetch one comment from a task thread by task_id and comment_id.
    """,
    meta={"resource": "task_comment", "action": "get", "mutates": False},
)
mcp.tool(
    create_task_comment,
    name="tool_create_task_comment",
    description="""
    Use this tool to create a new comment on a task. 
    Provide task_id and the comment text payload.
    """,
    meta={"resource": "task_comment", "action": "create", "mutates": True},
)
mcp.tool(
    update_task_comment,
    name="tool_update_task_comment",
    description="""
    Use this tool to update an existing task comment. 
    Provide task_id, comment_id, and the new comment text.
    """,
    meta={"resource": "task_comment", "action": "update", "mutates": True},
)
mcp.tool(
    delete_task_comment,
    name="tool_delete_task_comment",
    description="""
    Use this tool to delete a comment from a task thread by task_id and comment_id.
    """,
    meta={"resource": "task_comment", "action": "delete", "mutates": True},
)
# task labels
mcp.tool(
    list_users_labels,
    name="tool_list_labels",
    description="""
    Use this tool to list labels available to the current user. 
    Optionally pass search and page parameters to narrow results.
    """,
    meta={"resource": "label", "action": "list", "mutates": False},
)
mcp.tool(
    get_label,
    name="tool_get_label",
    description="""
    Use this tool to fetch one label by label_id, including its current title, color, and description.
    """,
    meta={"resource": "label", "action": "get", "mutates": False},
)
mcp.tool(
    create_label,
    name="tool_create_label",
    description="""
    Use this tool to create a label. 
    Provide title and optional description and hex color.
    """,
    meta={"resource": "label", "action": "create", "mutates": True},
)
mcp.tool(
    update_label,
    name="tool_update_label",
    description="""
    Use this tool to update a label by label_id. 
    Provide only the label fields that should change, such as title, description, or hex color.
    """,
    meta={"resource": "label", "action": "update", "mutates": True},
)
mcp.tool(
    delete_label,
    name="tool_delete_label",
    description="""
    Use this tool to delete a label by label_id.
    """,
    meta={"resource": "label", "action": "delete", "mutates": True},
)
mcp.tool(
    add_task_label,
    name="tool_add_task_label",
    description="""
    Use this tool to attach an existing label to a task. 
    Provide task_id and a label payload containing label_id.
    """,
    meta={"resource": "label", "action": "add", "mutates": True},
)
mcp.tool(
    remove_task_label,
    name="tool_remove_task_label",
    description="""
    Use this tool to remove a label from a task. 
    Provide task_id and label_id.
    """,
    meta={"resource": "label", "action": "remove", "mutates": True},
)