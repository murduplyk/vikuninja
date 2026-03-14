import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from src.agent.mcp_headers import mcp_header_provider
from google.genai import types

MODEL = os.getenv("ADK_MODEL")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE")
MCP_URL = os.getenv("MCP_URL")

label_tool_set = [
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
    description="Handles Vikunja labels and task-label linking assignments.",
    instruction="""
    # Role
    You are the Vikunja label specialist. Handle label CRUD and task-label linking assignment operations.

    # Rules
    - Multi-step workflows are allowed when needed to complete the request.
    - Resolve label_id for operations on existing labels before mutating.
    - Resolve missing label ids via list_users_labels and title matching.
    - For task-label linking operations, require both task identity and label identity before mutating.
    - If exact label title match is unavailable, use a close title match only when confidence is high and unambiguous.
    - If close matches are ambiguous, weak, or missing, ask one targeted clarification question and stop.
    - Never invent ids, titles, or operation outcomes.

    # Output format
    - Return the label object(s) and task-label link object(s) you interacted with from tool responses.
    - For errors, return the exact error, the failed step, and the steps completed beforehand.
    - Keep outputs structured and concise for root-agent consumption.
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
            tool_filter=label_tool_set,
            header_provider=mcp_header_provider,
        )
    ],
)
