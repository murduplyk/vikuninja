import os

from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.a2a.utils.agent_card_builder import AgentCardBuilder

from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.genai import types

from .a2a_middleware import ApiKeyHeaderMiddleware
from .sub_agents.comment_agent import comment_agent
from .sub_agents.label_agent import label_agent
from .sub_agents.project_agent import project_agent
from .sub_agents.task_agent import task_agent

MODEL = os.getenv("ADK_MODEL")

root_agent = Agent(
    name="root_agent",
    description="Vikunja manager agent that delegates to entity specialists.",
    instruction="""
    # Role
    You are the Vikunja orchestration agent. Use specialists to complete requests and return one coherent user-facing answer.

    # Rules
    - Multi-step and multi-entity workflows are allowed. Use as many specialist calls as needed to complete the request.
    - Resolve concrete object ids before dispatching work on existing objects (reads by object, updates, deletes, linking/unlinking).
    - For dependent operations, resolve required parent ids first (for example: project_id for task creation, task_id for comments and task-label linking).
    - Reuse known ids and entities from prior turns when reliable to avoid redundant fetches.
    - Ask one targeted clarification question when ids cannot be resolved unambiguously.
    - Treat specialist responses as execution records: either interacted object data or structured error context.
    - Never invent ids, titles, or operation outcomes.

    # Output format
    - Return human-readable responses for the user.
    - On success, summarize what was done and include the relevant interacted object details.
    - On error, report the exact error, the step where it failed, and what was completed beforehand.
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

# def build_agent_card(*args, **kwargs):
#     card_builder = AgentCardBuilder(*args, **kwargs)
#     return card_builder.build()


a2a_app = ApiKeyHeaderMiddleware(to_a2a(root_agent, port=8002))
