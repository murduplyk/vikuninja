import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models import LiteLlm
from google.adk.tools.mcp_tool import MCPToolset, McpToolset, StdioConnectionParams, StreamableHTTPConnectionParams
from google.adk.tools.toolbox_toolset import ToolboxToolset
from mcp import StdioServerParameters

load_dotenv()

root_agent = Agent(
    name="mcp_user",
    model=LiteLlm(model="ollama_chat/gemma3:27b-agent-mini"),
    description="A smart Agent that calls tools from MCP servers",
    instruction="""
        You are a helpful agent who can interact with vikunja Project Managment Tool via your tools
    """,
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=os.getenv("endpoint"),
            )
        )
    ],
)
