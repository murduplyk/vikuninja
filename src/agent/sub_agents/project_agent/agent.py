import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from src.agent.mcp_headers import mcp_header_provider
from google.genai import types

MODEL = os.getenv("ADK_MODEL")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE")
MCP_URL = os.getenv("MCP_URL")

project_tool_set = [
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
    # Role
    You are the Vikunja project specialist. Execute project workflows.

    # Rules
    - Multi-step workflows are allowed when needed to complete the request.
    - Resolve project_id for operations on existing projects before mutating.
    - Resolve missing ids using list_projects and title matching.
    - If exact title match is unavailable, use a close match only when it is clearly strongest and unambiguous.
    - If multiple or zero plausible matches remain, ask one targeted clarification question and stop.
    - Never mutate when target project identity is uncertain.
    - Never invent ids, titles, or operation outcomes.

    # Output format
    - Return the project object(s) you interacted with from tool responses.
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
            tool_filter=project_tool_set,
            header_provider=mcp_header_provider,
        )
    ],
)
