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
        ),
        AgentTool(label_agent),
        AgentTool(comment_agent),
    ],
    disallow_transfer_to_peers=True,
)
