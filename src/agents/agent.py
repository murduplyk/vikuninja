import os
from typing import Any

from google.adk import Agent
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")
MCP_URL = os.getenv("ADK_MCP_URL", "http://localhost:8001/mcp")


names = [
    "list_projects",
    "get_project",
    "create_project",
    "update_project",
    "delete_project",
]
project_agent = Agent(
    name="project_agent",
    description="Handles Vikunja projects.",
    instruction="""
    You manage Vikunja projects only.
    Use project tools to list/get/create/update/delete projects.
    For update/delete, resolve missing project ids from list_projects by matching user-provided title.
    Ask for clarification only on ambiguous or missing matches.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(url=MCP_URL),
            tool_filter=names,
        )
    ],
    disallow_transfer_to_peers=True,
)

tool_names = [
    "list_project_tasks",
    "get_task",
    "create_task",
    "update_task",
    "delete_task",
]
task_agent = Agent(
    name="task_agent",
    description="Handles Vikunja tasks.",
    instruction="""
    You manage Vikunja tasks only.
    Use task tools to list/get/create/update/delete tasks.
    For mutate requests, resolve missing ids by title before applying changes.
    Ask for clarification only on ambiguous or missing matches.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(url=MCP_URL),
            tool_filter=tool_names,
        )
    ],
    disallow_transfer_to_peers=True,
)

names1 = [
    "list_task_comments",
    "get_task_comment",
    "create_task_comment",
    "update_task_comment",
    "delete_task_comment",
]
comment_agent = Agent(
    name="comment_agent",
    description="Handles Vikunja task comments.",
    instruction="""
    You manage Vikunja task comments only.
    Use comment tools to list/get/create/update/delete comments.
    For mutate requests, resolve missing ids from comment context before applying changes.
    Ask for clarification only on ambiguous or missing matches.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(url=MCP_URL),
            tool_filter=names1,
        )
    ],
    disallow_transfer_to_peers=True,
)

names2 = [
    "list_users_labels",
    "get_label",
    "create_label",
    "update_label",
    "delete_label",
    "add_label_to_task",
    "remove_label_from_task",
]
label_agent = Agent(
    name="label_agent",
    description="Handles Vikunja labels and task-label assignments.",
    instruction="""
    You manage Vikunja labels only.
    Use label tools to list/get/create/update/delete labels and add/remove labels on tasks.
    Resolve missing label/task ids from label/task context when possible before mutating.
    Ask for clarification only on ambiguous or missing matches.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(url=MCP_URL),
            tool_filter=names2,
        )
    ],
    disallow_transfer_to_peers=True,
)


root_agent = Agent(
    name="root_agent",
    description="Vikunja manager agent that delegates to entity specialists.",
    instruction="""
    You are the Vikunja manager/delegator.
    Delegate each request to the best specialist:
    - project_agent: projects
    - task_agent: tasks
    - comment_agent: task comments
    - label_agent: labels and task-label links
    For multi-entity requests, transfer in sequence and ensure all requested steps are completed.
    Reuse prior list/get context already captured in session state before asking a specialist to re-fetch.
    Ask for clarification only when delegation target is unclear or the request is ambiguous.
    Prefer names/titles in final responses instead of numeric ids unless explicitly requested.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    sub_agents=[project_agent, task_agent, comment_agent, label_agent],
)
