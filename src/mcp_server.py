import fastmcp
from dotenv import load_dotenv

from src.api.labels import (
    add_label_to_task,
    create_label,
    delete_label,
    get_label,
    list_users_labels,
    remove_label_from_task,
    update_label,
)
from src.api.projects import (
    create_project,
    delete_project,
    get_project,
    list_projects,
    update_project,
)
from src.api.task_comments import (
    create_task_comment,
    delete_task_comment,
    get_task_comment,
    list_task_comments,
    update_task_comment,
)
from src.api.tasks import (
    create_task,
    delete_task,
    get_task,
    list_project_tasks,
    update_task,
)

mcp = fastmcp.FastMCP(
    name="vikuninja",
    instructions="""
    Vikunja management policy:
    - Resources: projects, tasks, task comments, labels, and task-label links.
    - Read flow: use list/get tools to gather requested state, then summarize concisely.
    - Mutation flow: before create/update/delete/link/unlink, resolve missing ids via relevant list tools and title/name matching.
    - Clarify only when there are multiple plausible matches or no reliable match.
    - For multi-step requests, run all required steps in dependency order and return one final result.
    - On any tool failure, report the exact error and do not continue with later mutations.
    - Never invent ids, names, or successful outcomes.
    """,
)

load_dotenv()

mcp.tool(get_project)
mcp.tool(list_projects)
mcp.tool(create_project)
mcp.tool(update_project)
mcp.tool(delete_project)

mcp.tool(list_project_tasks)
mcp.tool(get_task)
mcp.tool(create_task)
mcp.tool(update_task)
mcp.tool(delete_task)

mcp.tool(list_task_comments)
mcp.tool(get_task_comment)
mcp.tool(create_task_comment)
mcp.tool(update_task_comment)
mcp.tool(delete_task_comment)

mcp.tool(get_label)
mcp.tool(list_users_labels)
mcp.tool(create_label)
mcp.tool(update_label)
mcp.tool(delete_label)
mcp.tool(add_label_to_task)
mcp.tool(remove_label_from_task)
