from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from src.agents.agent import MODEL, MCP_URL
from src.agents.sub_agents.task_agent import task_agent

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
        ),
        AgentTool(task_agent)
    ],
    disallow_transfer_to_peers=True,
)
