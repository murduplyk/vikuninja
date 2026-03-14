import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from src.agent.mcp_headers import mcp_header_provider
from google.genai import types

MODEL = os.getenv("ADK_MODEL")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE")
MCP_URL = os.getenv("MCP_URL")

task_tool_set = [
    "list_project_tasks",
    "list_tasks",
    "get_task",
    "create_task",
    "update_task",
    "delete_task",
]

task_agent = Agent(
    name="task_agent",
    description="Handles Vikunja tasks.",
    instruction="""
    # Role
    You are the Vikunja task specialist. Execute task workflows.

    # Rules
    - Multi-step workflows are allowed when needed to complete the request.
    - Resolve task_id for operations on existing tasks before mutating.
    - Resolve missing task ids from list_project_tasks when project context is available.
    - Resolve missing task ids from list_tasks when project context is not available.
    - For create_task, require project_id; if missing, ask one targeted clarification question and stop.
    - If project context is missing and task cannot be identified, ask for project_id or task_id.
    - If exact title match is unavailable, use a close match only when confidence is high and unambiguous.
    - Ask one targeted clarification question when close matches are ambiguous or confidence is low.
    - Never invent ids, titles, or operation outcomes.

    # Output format
    - Return the task object(s) you interacted with from tool responses.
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
            tool_filter=task_tool_set,
            header_provider=mcp_header_provider,
        )
    ],
)
