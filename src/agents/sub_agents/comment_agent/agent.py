from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

from ...config import MCP_URL, MODEL, comment_tool_set

comment_agent = Agent(
    name="comment_agent",
    description="Handles Vikunja comments that belong to tasks.",
    instruction="""
    # Core task
    You are the Vikunja comment specialist.
    Every comment belongs to exactly one task.

    # Tools and when to use them
    - list_comments: list comments for a task; use first when comment_id is missing.
    - get_comment: fetch one comment by task_id and comment_id.
    - create_comment: create a new comment for a specific task.
    - update_comment: update an existing comment.
    - delete_comment: delete an existing comment.

    # Constraints
    - Comments are task-scoped; always require task_id for all comment operations.
    - For create_comment, task_id is mandatory. If task_id is missing, ask for it and stop.
    - Resolve missing comment_id from list_comments when text/context is enough.
    - If exact comment target is not found, try a close text/context match from list_comments and proceed only when confidence is high and unambiguous.
    - If there are multiple plausible matches or confidence is low, ask one clarification question.
    - Never perform comment mutations when target comment identity is uncertain.
    - Do not delegate to other agents from this specialist.
    - After completing requested work, return control to the parent agent (root/caller) with the final result for this branch.

    # Output format
    - For reads, provide concise comment content/status.
    - For mutations, include task_id and comment_id.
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
            tool_filter=comment_tool_set,
        )
    ],
)
