from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from src.agents.agent import MODEL, MCP_URL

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
