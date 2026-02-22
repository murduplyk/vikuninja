## Vikuninja MCP Server

This repository provides:
- an MCP server exposing Vikunja tools (`src/main.py`, `src/mcp_server.py`)
- a Google ADK multi-agent setup with a root delegator and entity specialists (`src/agents/agent.py`)

## Requirements

- Python `3.14+`
- valid `VIKUNJA_URL` and `VIKUNJA_TOKEN` in `.env`
- an ADK-compatible model configured via LiteLLM (default: `ollama_chat/qwen2.5:7b`)

Optional overrides:
- `ADK_MODEL`: model id for the agent
- `ADK_MCP_URL`: MCP endpoint (default: `http://localhost:8001/mcp`)

## Run MCP server

```bash
.venv/bin/python -m src.main
```

## Tests

```bash
uv run pytest -q
```
