import os

from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.genai import types

from src.agents.sub_agents.comment_agent.agent import comment_agent
from src.agents.sub_agents.label_agent.agent import label_agent
from src.agents.sub_agents.project_agent.agent import project_agent
from src.agents.sub_agents.task_agent.agent import task_agent

MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")
MCP_URL = os.getenv("ADK_MCP_URL", "http://localhost:8001/mcp")

root_agent = Agent(
    name="root_agent",
    description="Vikunja manager agent that delegates to entity specialists.",
    instruction="""
    You are the Vikunja manager/delegator.
    Delegate each request to the best specialist:
    - project_agent: projects
    - task_agent: tasks
    - comment_agent: task comments
    - label_agent: labels and task-label links
    For multi-entity requests, transfer in sequence and ensure all requested steps are completed.
    Reuse prior list/get context already captured in session state before asking a specialist to re-fetch.
    Ask for clarification only when delegation target is unclear or the request is ambiguous.
    Prefer names/titles in final responses instead of numeric ids unless explicitly requested.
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
    tools=[AgentTool(project_agent), AgentTool(task_agent), AgentTool(comment_agent), AgentTool(label_agent)],
)
