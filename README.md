# mcp-vikuninja

Vikunja automation stack that bundles:
- an MCP server with project/task/comment/label tools,
- a Google ADK A2A agent that delegates to specialists,
- a small auth helper API to register users and mint API tokens.

## Services

- MCP server: `streamable-http` on `http://localhost:8001/mcp`
- A2A agent server: `http://localhost:8002`
- Auth API: `http://localhost:8003`
  - `POST /auth/register` registers a user and returns a Vikunja API token.

## Requirements

- Python `3.14+`
- `uv`
- A running Vikunja instance
- Docker (only for running tests)

## Environment

Required for all services:

```bash
VIKUNJA_URL=https://your-vikunja-instance/api/v1
OLLAMA_API_BASE=http://localhost:11434
```

Required for A2A agent server:

```bash
ADK_MODEL=ollama_chat/qwen2.5:7b
```

## Setup

```bash
uv sync
```

## Run

Starts MCP, A2A, and Auth API together:

```bash
uv run python -m src.main
```

## Auth flow for A2A requests

The A2A server forwards the incoming `Authorization` header to Vikunja API calls.
Use a `Bearer <token>` header when invoking the agent so tool calls can authenticate.

## Tests

```bash
uv run pytest -q
```

Tests use `test.env` (loaded via `pytest-dotenv`) for `VIKUNJA_URL` and spin up a
