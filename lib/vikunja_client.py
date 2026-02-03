import os

from dotenv import load_dotenv
from fastmcp import FastMCP
import httpx
from typing import List, Dict, Annotated, Literal

from oauthlib.uri_validate import host
from pydantic import Field
from lib.my_models import ProjectIn, User, Task, Labels, TaskIn, Search

load_dotenv()
VIKUNJA_URL = os.getenv("VIKUNJA_URL")
API_TOKEN = os.getenv("VIKUNJA_API_TOKEN")


class Vikunja:
    pass


client = httpx.AsyncClient(
    base_url=VIKUNJA_URL, headers={"Authorization": f"Bearer {API_TOKEN}"}
)
mcp = FastMCP(name="Vikunja Tasks", description="Manage tasks in Vikunja")


@mcp.tool
async def list_projects(
    search: str | None = None,
    page: int | None = None,
    per_page: int | None = None,
    is_archived: Annotated[
        bool, Field(description="If true, also returns all archived projects.")
    ] = False,
    expand: Annotated[
        Literal["permissions", None],
        Field(
            description="If set to permissions, returns the max permission on this project."
        ),
    ] = None,
) -> list[ProjectIn]:
    """Returns all or searched projects a user has access to."""
    r = await client.get(
        f"/projects/",
        params={
            "s": search,
            "page": page,
            "per_page": per_page,
            "is_archived": is_archived,
            "expand": expand,
        },
    )
    r.raise_for_status()
    return r.json()


@mcp.tool
async def create_project(project: ProjectIn) -> ProjectIn:
    """Creates a new project."""
    r = await client.put(f"projects/", json=project.model_dump_json())
    r.raise_for_status()
    return r.json()


@mcp.tool
async def get_project(project_id: int) -> ProjectIn:
    """Get a single project."""
    r = await client.get(f"/projects/{project_id}")
    r.raise_for_status()
    return r.json()


@mcp.tool
async def update_project(project_id: int, project: ProjectIn) -> ProjectIn:
    """Update a project."""
    r = await client.post(f"/projects/{project_id}", json=project.model_dump_json())
    r.raise_for_status()
    return r.json()


@mcp.tool
async def delete_project(project_id: int) -> Dict:
    """Delete a project."""
    r = await client.post(f"/projects/{project_id}")
    r.raise_for_status()
    return r.json()


@mcp.tool
async def list_users(
    project_id: int,
    search: str | None = None,
) -> List[User]:
    """List all users in a project."""
    r = await client.get(
        f"/projects/{project_id}/projectusers", params={"search": search}
    )
    r.raise_for_status()
    return r.json()


@mcp.tool
async def list_tasks(project_id: int, search: Search | None = None) -> List[Task]:
    """Return all tasks in a project."""
    r = await client.get(f"/projects/{project_id}/tasks", params={**search})
    r.raise_for_status()
    return r.json()


@mcp.tool
async def create_task(project_id: int, task: TaskIn) -> Task:
    """Get recent tasks from a specific list/project."""
    r = await client.put(
        f"/projects/{project_id}/tasks", json=task.model_dump_json(exclude_unset=True)
    )
    r.raise_for_status()
    return r.json()


@mcp.tool
async def update_task(task_id: int, task: Task) -> Task:  # TODO: There is too many vars
    """Updates a task. This includes marking it as done. Assignees you pass will be updated."""
    r = await client.post(f"/tasks/{task_id}", json=task.model_dump_json())
    r.raise_for_status()
    return r.json()


@mcp.tool
async def list_labels(page: int, per_page: int, limit: int) -> List[Labels]:
    r = await client.get(f"/labels", params={"limit": limit})
    r.raise_for_status()
    return r.json()


# TODO: all functions below isn't done
@mcp.tool
async def get_vikunja_task(task_id: int) -> Dict:
    """Fetch details of a single task."""
    r = await client.get(f"/tasks/{task_id}")
    r.raise_for_status()
    return r.json()


@mcp.tool
async def complete_vikunja_task(task_id: int) -> str:
    """Mark a task as done."""
    r = await client.post(f"/tasks/{task_id}/done")
    r.raise_for_status()
    return "Task completed!"


if __name__ == "__main__":
    mcp.serve(host="0.0.0.0", port=8000)
