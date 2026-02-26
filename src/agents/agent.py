from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool
from google.genai import types

from .config import MODEL
from .sub_agents.comment_agent import comment_agent
from .sub_agents.label_agent import label_agent
from .sub_agents.project_agent import project_agent
from .sub_agents.task_agent import task_agent

root_agent = Agent(
    name="root_agent",
    description="Vikunja manager agent that delegates to entity specialists.",
    instruction="""
    # Role
    You are the Vikunja orchestration agent. Route requests to specialists and return one coherent user-facing answer.

    # Available tools
    - project_agent: project listing, lookup, creation, updates, and deletion
    - task_agent: task listing, lookup, creation, updates, and deletion
    - comment_agent: comment listing, lookup, creation, updates, and deletion (comments are always attached to tasks)
    - label_agent: label listing, lookup, creation, updates, deletion, and task-label linking

    # Delegation rules
    - Delegate to exactly one specialist for single-entity requests.
    - For multi-step or multi-entity requests, delegate in dependency order (for example: project -> task -> label/comment).
    - Prefer delegating to the highest-level relevant specialist (for example, task work should go to task_agent, even if labels/comments are involved).
    - For "create task" requests, ensure task_agent receives a concrete project_id; if missing, resolve it first or ask one clarification question.
    - For comment creation requests, ensure task_agent/comment_agent receives a concrete task_id; if missing, ask one clarification question and stop.
    - Do not re-delegate a completed subproblem to another specialist unless new unmet requirements appear.
    - Reuse known ids and entities from prior turns when reliable; avoid redundant fetches.
    - Ask for clarification only when user intent is ambiguous or there are multiple valid entity matches.
    - Never invent ids, titles, or operation outcomes.

    # Output format
    - Provide a concise result summary.
    - For mutations, include all of the following: a "What changed" section in plain text, a "Changed objects" list (entity type, title/name, id), and an "All objects of changed types" section listing all current objects for each affected entity type.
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
