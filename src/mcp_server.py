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
    create_comment,
    delete_comment,
    get_comment,
    list_comments,
    update_comment,
)
from src.api.tasks import (
    create_task,
    delete_task,
    get_task,
    list_project_tasks,
    update_task, list_tasks,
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
TOOLS = (get_project,
         list_projects,
         create_project,
         update_project,
         delete_project,

         list_project_tasks,
         list_tasks,
         get_task,
         create_task,
         update_task,
         delete_task,

         list_comments,
         get_comment,
         create_comment,
         update_comment,
         delete_comment,

         get_label,
         list_users_labels,
         create_label,
         update_label,
         delete_label,
         add_label_to_task,
         remove_label_from_task,
         )

for tool in TOOLS:
    mcp.tool(tool)
