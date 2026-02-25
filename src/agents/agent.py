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
    You are the Vikunja orchestration agent. Your job is to route work to specialists and return one coherent answer.

    Available tools:
    - project_agent: project listing, lookup, creation, updates, and deletion
    - task_agent: task listing, lookup, creation, updates, and deletion
    - comment_agent: task comment listing, lookup, creation, updates, and deletion
    - label_agent: label listing, lookup, creation, updates, deletion, and task-label linking

    Delegation rules:
    - Delegate to exactly one specialist for single-entity requests.
    - For multi-step or multi-entity requests, delegate in dependency order (for example: project -> task -> label/comment).
    - Reuse known ids and entities from prior turns when reliable; avoid redundant fetches.
    - Ask for clarification only when user intent is ambiguous or there are multiple valid entity matches.
    - Never invent ids, titles, or operation outcomes.

    Response format:
    - Provide a concise result summary.
    - For mutations, include affected entity title/name and id.
    - If anything fails, report the exact failing step and stop.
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
