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
- Docker (for containers and tests)

## Environment

Required for all services:

```bash
VIKUNJA_URL=https://your-vikunja-instance/api/v1
```

Required for A2A agent server:

```bash
ADK_MODEL=ollama_chat/qwen2.5:7b
MCP_URL=http://localhost:8001/mcp
```

Optional (only if you are using Ollama via LiteLLM):

```bash
OLLAMA_API_BASE=http://localhost:11434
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

## Docker

Build and run the image:

```bash
docker build -t mcp-vikuninja .
docker run --rm \
  -p 8001:8001 -p 8002:8002 -p 8003:8003 \
  -e VIKUNJA_URL=https://your-vikunja-instance/api/v1 \
  -e ADK_MODEL=ollama_chat/qwen2.5:7b \
  -e MCP_URL=http://localhost:8001/mcp \
  mcp-vikuninja
```

Or use Compose:

```bash
docker compose up --build
```

Note: the provided `docker-compose.yml` exposes ports `8002` and `8003` only.
If you want direct access to the MCP server, add port `8001` and set `MCP_URL`
inside the container to `http://localhost:8001/mcp`.

## Auth flow for A2A requests

The A2A server forwards the incoming `Authorization` header to Vikunja API calls.
Use a `Bearer <token>` header when invoking the agent so tool calls can authenticate.

## Auth API

Base URL: `http://localhost:8003`

### `POST /auth/register`

Registers a Vikunja user, logs in, and creates a Vikunja API token in one call.

Request body:

```json
{
  "user_register": {
    "username": "demo",
    "password": "change-me-please",
    "email": "demo@example.com",
    "language": "en"
  },
  "token_register": {
    "title": "demo-token",
    "permissions": ["all"],
    "expires_at": "2026-03-02T21:25:13Z"
  }
}
```

Response body (token object):

```json
{
  "id": 1,
  "title": "demo-token",
  "token": "tk_...",
  "permissions": { "projects": ["read_all", "read_one"] },
  "created": "2026-03-02T21:25:13Z",
  "expires_at": "2026-03-02T21:25:13Z"
}
```

Notes:
- `username` cannot contain a dot (`.`).
- `permissions` accepts `["all"]` or a list of Vikunja permission groups.
- Errors are returned as standard HTTP errors with a JSON body `{ "code": <int>, "message": <string> }`.

Vikunja permission groups:

```text
filters
labels
migration
notifications
other
projects
projects_shares
projects_teams
projects_users
projects_views
projects_views_tasks
projects_webhooks
reactions
tasks
tasks_assignees
tasks_attachments
tasks_comments
tasks_labels
tasks_relations
teams
teams_members
webhooks
```

## Tests

```bash
uv run pytest -q
```

Tests use `test.env` (loaded via `pytest-dotenv`) for `VIKUNJA_URL` and spin up a
