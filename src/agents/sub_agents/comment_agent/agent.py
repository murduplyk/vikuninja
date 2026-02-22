from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from src.agents.agent import MODEL, MCP_URL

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
