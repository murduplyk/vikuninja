# mcp-vikuninja

Vikunja MCP server plus Google ADK agents for project, task, comment, and label workflows.

## What is included

- MCP server entrypoint: `src/main.py`
- MCP tool registration: `src/mcp_server.py`
- ADK root + specialists: `src/agents/`

## Requirements

- Python `3.14+`
- `uv` installed
- Vikunja credentials in `.env`

Required `.env` values:

```bash
VIKUNJA_URL=https://your-vikunja-instance/api/v1
VIKUNJA_TOKEN=your-api-token
```

Optional ADK values:

```bash
ADK_MODEL=ollama_chat/qwen2.5:7b
ADK_MCP_URL=http://localhost:8001/mcp
```

## Setup

```bash
uv sync
```

## Run the MCP server

```bash
uv run python -m src.main
```

The server runs with `streamable-http` transport on port `8001`.

## Run tests

```bash
uv run pytest -q
```
