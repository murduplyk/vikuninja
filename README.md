## Vikuninja Agent

This repo contains:
- an MCP server exposing Vikunja tools (`src/main.py`, `src/mcp_server.py`)
- an ADK agent configured to use that MCP server (`src/agents/agent.py`)
- a local chat runner for interactive testing (`src/agents/chat.py`)

## Requirements

- Python 3.14+
- valid `VIKUNJA_URL` and `VIKUNJA_TOKEN` in `.env`
- an ADK-compatible model configured via LiteLLM (default: `ollama_chat/qwen2.5:7b`)

Optional overrides:
- `ADK_MODEL`: model id for the agent
- `ADK_MCP_URL`: MCP endpoint (default `http://localhost:8001/mcp`)

## Run

1. Start MCP server:

```bash
.venv/bin/python -m src.main
```

2. In another terminal, run the chat agent:

```bash
.venv/bin/python -m src.agents.chat
```

Or via installed script:

```bash
uv run vikuninja-agent
```

Use `/exit` to end the chat session.
