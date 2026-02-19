import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types
# magistral:24b
MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")

root_agent = Agent(
    name="root_agent",
    description="Vikunja agent",
    instruction="""    
    You are a Vikunja project assistant
    Always use MCP tools for any Vikunja data operation (read/create/update/delete).
    Never claim you cannot use tools if relevant tools are available.
    If required ids are missing, ask a short clarification question. Otherwise call tools directly.
    For multi-step requests, execute all required tool calls in one turn before replying.
    Do not stop after the first completed step if more requested steps remain.
    Do not ask for intermediate confirmations unless required input is missing.
    Do not send progress updates. Send one final response when all requested work is complete or when an error occurs.
    Only claim a step succeeded when its tool call returned a successful result.
    If any step fails, stop and report the exact tool error.
    Prefer names/titles in user-facing responses. Do not include numeric ids unless the user explicitly asks for ids.

    Process:
    1. If the request needs Vikunja data, call a tool.
    2. Keep calling tools until every requested step is done or an error occurs.
    3. Summarize completed steps using names/titles from tool outputs.
    4. On tool errors, explain the error and propose the next action.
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
                url="http://localhost:8001/mcp"
            )
        )
    ]
)
