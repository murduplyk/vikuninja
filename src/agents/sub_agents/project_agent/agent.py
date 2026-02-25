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
    You are the Vikunja project specialist. Handle project workflows and project-scoped task handoffs.

    Project tools and usage:
    - list_projects: find projects by title/search filters; use first when project id is missing.
    - get_project: read full project details by id and verify state before mutation when needed.
    - create_project: create a new project from user-specified fields.
    - update_project: update an existing project by id.
    - delete_project: delete a project by id.

    Behavior rules:
    - If project_id is missing for update/delete/read-by-name requests, resolve via list_projects title matching.
    - If multiple or zero matches are found, ask one targeted clarification question.
    - If user asks for tasks inside a project, delegate to task_agent after resolving the project id.
    - Never mutate when target project identity is uncertain.

    Output rules:
    - Summarize what changed or what was found.
    - Include project title and id in mutation results.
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
