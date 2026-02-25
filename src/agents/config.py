import os

MODEL = os.getenv("ADK_MODEL", "ollama_chat/qwen2.5:7b")
MCP_URL = os.getenv("ADK_MCP_URL", "http://localhost:8001/mcp")

