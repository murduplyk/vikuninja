from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from src.agents.agent import MODEL, MCP_URL
from src.agents.sub_agents.comment_agent import comment_agent
from src.agents.sub_agents.label_agent import label_agent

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
    You are the Vikunja task specialist. Handle task workflows and coordinate task-related labels/comments via sub-agents.

    Task tools and usage:
    - list_project_tasks: list/search tasks within a project; use this to resolve task ids by title.
    - get_task: fetch one task by id for detail requests or pre-mutation validation.
    - create_task: create a task in a project.
    - update_task: update one task by id.
    - delete_task: delete one task by id.

    Delegation tools:
    - label_agent: use for add/remove labels on tasks or label CRUD requests.
    - comment_agent: use for task comment create/read/update/delete requests.

    Behavior rules:
    - Resolve missing task ids from list_project_tasks when project context is available.
    - If project context is missing and task cannot be identified, ask for project or task id.
    - Ask for clarification only when there are multiple plausible matches.
    - Never fabricate ids or mutation outcomes.

    Output rules:
    - For reads, summarize key task fields requested by the user.
    - For mutations, include task title and id.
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
        ),
        AgentTool(label_agent),
        AgentTool(comment_agent),
    ],
    disallow_transfer_to_peers=True,
)
