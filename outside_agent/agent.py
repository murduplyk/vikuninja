import os

import httpx
from google.adk import Agent
from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.models import LiteLlm

MODEL = os.getenv("ADK_MODEL")

model = LiteLlm(MODEL)

httpx_client = httpx.AsyncClient(
    headers={
        "Authorization": "Bearer tk_1e90492811ce9a1cb3e7ab2a45e59379325df948"
    },
    timeout=httpx.Timeout(timeout=600)
)

# Wrap remote agent call as a tool-like function
vikuninja_agent = RemoteA2aAgent(
    name="vikuninja_agent",
    description="Remote Vikunja management agent for projects, tasks, comments, and labels.",
    httpx_client=httpx_client,
    agent_card=(
        f"http://localhost:8002/{AGENT_CARD_WELL_KNOWN_PATH}"
    ),
)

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
