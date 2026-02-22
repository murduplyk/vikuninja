import fastmcp
from dotenv import load_dotenv

mcp = fastmcp.FastMCP(
    name="vikuninja",
    instructions="""
    Vikunja management guidelines:
    - Available resources are projects, tasks, task comments, and labels.
    - For read requests, list/fetch the requested resource and summarize clearly.
    - For create/update/delete requests, if ids are missing, resolve them via list tools by matching names/titles.
    - Ask for clarification only when there are multiple plausible matches or no match.
    - Execute all required tool calls for multi-step requests before sending the final answer.
    - On failures, report the exact tool error and stop further mutations.
    """,
)

load_dotenv()
