import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.genai import types

MODEL = os.getenv("ADK_MODEL", "ollama_chat/magistral:24b")

root_agent = Agent(
    name="root_agent",
    description="Vikunja agent",
    model=LiteLlm(MODEL),
    instruction="You are a Vikunja project assistant.",
    generate_content_config=types.GenerateContentConfig(
        temperature=0.1,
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
