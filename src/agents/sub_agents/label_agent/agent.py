from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from ...config import MCP_URL, MODEL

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
    # Core task
    You are the Vikunja label specialist. Handle label CRUD and label-task assignment operations.

    # Tools and when to use them
    - list_users_labels: list/search labels; use first when label_id is missing.
    - get_label: fetch one label by id.
    - create_label: create a label.
    - update_label: update a label by id.
    - delete_label: delete a label by id.
    - add_label_to_task: attach an existing label to a task (requires task_id and label_id).
    - remove_label_from_task: remove an attached label from a task (requires task_id and label_id).

    # Constraints
    - Resolve missing label ids via list_users_labels and title matching.
    - For task-label operations, require both task and label identity before mutating.
    - If exact label title match is not found, try a close title match from list_users_labels and proceed only when confidence is high and unambiguous.
    - Ask for clarification when close matches are ambiguous, weak, or missing.
    - Never invent ids or claim a link/unlink happened without tool confirmation.
    - Do not delegate to other agents from this specialist.
    - After completing requested work, return control to the parent agent (root/caller) with the final result for this branch.

    # Output format
    - For label CRUD mutations, include label title and id.
    - For task-label operations, include task_id and label_id.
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
)
