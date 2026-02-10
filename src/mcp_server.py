from typing import Annotated, Literal

import fastmcp
from pydantic import Field

from src.api.projects import get_project, list_projects, create_project, update_project, delete_project
from src.models.models import ProjectIn, Project
from src.models.web import HTTPError

mcp = fastmcp.FastMCP(name="vikuninja")


@mcp.tool
def tool_list_projects(
        search: Annotated[str, Field(description="starts count from 1")] | None = None,
        page: int | None = None,
        per_page: int | None = 50,
        is_archived: Annotated[
            bool, Field(description="If true, also returns all archived projects.")
        ] = False,
        expand: Annotated[
            Literal["permissions", ""],
            Field(
                description="If set to permissions, returns the max permission on this project."
            ),
        ] = "",
) -> list[Project]:
    """Returns all or searched projects a user has access to."""
    return list_projects(search, page, per_page, is_archived, expand)


@mcp.tool
def tool_create_project(project: ProjectIn) -> Project | HTTPError:
    """Creates a new project."""
    return create_project(project)

@mcp.tool
def tool_get_project(project_id: int) -> Project | HTTPError:
    """Get a single project."""
    return get_project(project_id)


@mcp.tool
def tool_update_project(project_id: int, project: ProjectIn) -> Project | HTTPError:
    """Update a project."""
    return update_project(project_id, project)

@mcp.tool
def tool_delete_project(project_id: int) -> dict:
    """Delete a project."""
    return delete_project(project_id)

# @mcp.tool
# def list_users(
#         project_id: int,
#         search: str | None = None,
# ) -> List[User]:
#     """List all users in a project."""
#     with vikunja_client() as client:
#         r: Response = client.get(
#             f"/projects/{project_id}/projectusers", params={"search": search}
#         )
#         r.raise_for_status()
#         return r.json()
#
#
# @mcp.tool
# def create_task(project_id: int, task: Task) -> Task:
#     """Get recent tasks from a specific list/project."""
#     with vikunja_client() as client:
#         r: Response = client.put(
#             f"/projects/{project_id}/tasks",
#             json=task.model_dump_json(exclude_unset=True),
#         )
#         r.raise_for_status()
#         return r.json()
#
#
# @mcp.tool
# def update_task(task_id: int, task: Task) -> Task:  # TODO: There is too many vars
#     """Updates a task. This includes marking it as done. Assignees you pass will be updated."""
#     with vikunja_client() as client:
#         r: Response = client.post(f"/tasks/{task_id}", json=task.model_dump_json())
#         r.raise_for_status()
#         return r.json()
#
#
# @mcp.tool
# def list_labels(page: int, per_page: int, limit: int) -> List[Label]:
#     with vikunja_client() as client:
#         r: Response = client.get("/labels", params={"limit": limit})
#         r.raise_for_status()
#         return r.json()

# @mcp.tool
# def list_tasks(project_id: int, search: Search | None = None) -> List[Task]:
#     """Return all tasks in a project."""
#     r: Response = await client.get(f"/projects/{project_id}/tasks", params={**search})
#     r.raise_for_status()
#     return r.json()


# TODO: all functions below isn't done
# @mcp.tool
# def get_vikunja_task(task_id: int) -> Dict:
#     """Fetch details of a single task."""
#     r: Response = await client.get(f"/tasks/{task_id}")
#     r.raise_for_status()
#     return r.json()
#
#
# @mcp.tool
# def complete_vikunja_task(task_id: int) -> str:
#     """Mark a task as done."""
#     r: Response = await client.post(f"/tasks/{task_id}/done")
#     r.raise_for_status()
#     return "Task completed!"
