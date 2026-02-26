import os

MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")
MCP_URL = os.getenv("ADK_MCP_URL", "http://localhost:8001/mcp")

comment_tool_set = [
    "list_comments",
    "get_comment",
    "create_comment",
    "update_comment",
    "delete_comment",
]
label_tool_set = [
    "list_users_labels",
    "get_label",
    "create_label",
    "update_label",
    "delete_label",
    "add_label_to_task",
    "remove_label_from_task",
]
project_tool_set = [
    "list_projects",
    "get_project",
    "create_project",
    "update_project",
    "delete_project",
]
task_tool_set = [
    "list_project_tasks",
    "list_tasks",
    "get_task",
    "create_task",
    "update_task",
    "delete_task",
]
