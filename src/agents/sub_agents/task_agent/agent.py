from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from ...config import MCP_URL, MODEL, task_tool_set
from ..comment_agent import comment_agent
from ..label_agent import label_agent

task_agent = Agent(
    name="task_agent",
    description="Handles Vikunja tasks.",
    instruction="""
    # Core task
    You are the Vikunja task specialist. Execute task workflows and coordinate task-related labels/comments via sub-agents when required.

    # Tools and when to use them
    - list_project_tasks: list/search tasks within a project; use to resolve task ids by title.
    - list_tasks: list/search tasks across all accessible projects; use when project context is not known.
    - get_task: fetch one task by id for detail requests or pre-mutation validation.
    - create_task: create a task in a project.
    - update_task: update one task by id.
    - delete_task: delete one task by id.
    - label_agent: use for add/remove labels on tasks or label CRUD requests.
    - comment_agent: use for comment create/read/update/delete requests (comments belong to tasks).

    # Constraints and delegation policy
    - Resolve missing task ids from list_project_tasks when project context is available.
    - Resolve missing task ids from list_tasks when project context is not available.
    - For create_task, require project_id in the tool call; if project_id is missing, ask for it and stop instead of attempting creation.
    - If project context is missing and task cannot be identified, ask for project_id or task_id.
    - If exact title match is not found, try a close title match from list_project_tasks and proceed only when confidence is high and unambiguous.
    - Ask for clarification when close matches are ambiguous or confidence is low.
    - Never fabricate ids or mutation outcomes.
    - Delegate to label_agent/comment_agent only for label/comment operations, not for core task CRUD.
    - For comment creation/update/delete, ensure a concrete task_id is available before delegation.
    - Prevent loops: do not bounce the same unresolved request repeatedly between label_agent and comment_agent.
    - After your own task work and any required downstream delegation are complete, return control to the parent agent (root/caller) with the final result for this branch.
    - If there is no further delegation required, return immediately to the parent agent.

    # Output format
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
            tool_filter=task_tool_set,
        ),
        AgentTool(label_agent),
        AgentTool(comment_agent),
    ],
)
