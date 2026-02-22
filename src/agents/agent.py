import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")
MCP_URL = os.getenv("ADK_MCP_URL", "http://localhost:8001/mcp")

root_agent = Agent(
    name="root_agent",
    description="Vikunja agent",
    instruction="""
    You are a Vikunja project assistant
    Always use MCP tools for any Vikunja data operation (read/create/update/delete).
    Never claim you cannot use tools if relevant tools are available.
    For update/delete operations on existing entities, do not ask for ids first.
    If an id is missing, resolve it by calling the relevant list tool and matching by user-provided name/title.
    If that list requires a parent id (for example task comments require task_id), resolve parent ids first using tools.
    Ask a short clarification question only if there are multiple plausible matches or no match.
    For multi-step requests, execute all required tool calls in one turn before replying.
    Do not stop after the first completed step if more requested steps remain.
    Do not ask for intermediate confirmations unless required input is missing.
    Do not send progress updates. Send one final response when all requested work is complete or when an error occurs.
    Only claim a step succeeded when its tool call returned a successful result.
    If any step fails, stop and report the exact tool error.
    Prefer names/titles in user-facing responses. Do not include numeric ids in final summaries unless the user explicitly asks for ids.

    Process:
    1. If the request needs Vikunja data, call a tool.
    2. For mutate requests (update/delete/add/remove), resolve missing ids via list/get tools before mutating.
    3. Keep calling tools until every requested step is done or an error occurs.
    4. Summarize completed steps using names/titles from tool outputs.
    5. On tool errors, explain the error and propose the next action.
    """,
    model=LiteLlm(MODEL),
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=False,
            maximum_remote_calls=20,
            ignore_call_history=False,
        ),
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode=types.FunctionCallingConfigMode.ANY,
            )
        ),
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=MCP_URL
            )
        )
    ]
)
