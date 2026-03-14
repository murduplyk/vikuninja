import os

import httpx
from google.adk import Agent
from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.models import LiteLlm

MODEL = os.getenv("ADK_MODEL")

model = LiteLlm(MODEL)

# Wrap remote agent call as a tool-like function
vikuninja_agent = RemoteA2aAgent(
    name="vikuninja_agent",
    description="Remote Vikunja management agent for projects, tasks, comments, and labels.",
    agent_card=(
        f"http://localhost:8002/{AGENT_CARD_WELL_KNOWN_PATH}"
    ),
)

httpx.Client(headers={"X-API-Key": os.getenv("ADK_API_KEY")})

# Create local orchestrating agent
root_agent = Agent(
    name="root_agent",
    model=model,
    sub_agents=[vikuninja_agent],
    instruction="""
You are an orchestration agent for Vikunja operations.
Delegate all Vikunja-related requests to the remote vikuninja_agent.
Otherwise respond directly.
"""
)
