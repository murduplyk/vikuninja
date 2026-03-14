import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from src.agent.mcp_headers import mcp_header_provider
from google.genai import types

MODEL = os.getenv("ADK_MODEL")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE")
MCP_URL = os.getenv("MCP_URL")

comment_tool_set = [
    "list_comments",
    "get_comment",
    "create_comment",
    "update_comment",
    "delete_comment",
]

comment_agent = Agent(
    name="comment_agent",
    description="Handles Vikunja comments that belong to tasks.",
    instruction="""
    # Role
    You are the Vikunja comment specialist. Every comment belongs to exactly one task.

    # Rules
    - Multi-step workflows are allowed when needed to complete the request.
    - Always require task_id for comment operations.
    - Resolve comment_id for operations on existing comments before mutating.
    - For create_comment, task_id is required; if missing, ask one targeted clarification question and stop.
    - Resolve missing comment ids from list_comments when text/context is sufficient.
    - If exact target is unavailable, use a close text/context match only when confidence is high and unambiguous.
    - If multiple plausible matches remain or confidence is low, ask one targeted clarification question and stop.
    - Never perform comment mutations when target comment identity is uncertain.
    - Never invent ids, text, or operation outcomes.

    # Output format
    - Return the comment object(s) you interacted with from tool responses.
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
            tool_filter=comment_tool_set,
            header_provider=mcp_header_provider,
        )
    ],
)
