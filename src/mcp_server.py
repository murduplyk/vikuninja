import os
from contextlib import contextmanager
from typing import Annotated, Literal, Dict, List

import fastmcp
import httpx
from fastmcp.exceptions import ToolError
from httpx import Response
from pydantic import Field
from src.models.auth import Token
from src.models.models import Project, Task, Label, ProjectIn
from src.models.user import User, Login
from src.models.web import HTTPError

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_API_TOKEN")

headers = {"Authorization": f"Bearer {VIKUNJA_TOKEN}"}

mcp = fastmcp.FastMCP(name="vikuninja")



@contextmanager
def vikunja_client():
    with httpx.Client(base_url=os.getenv("VIKUNJA_URL"),
                      headers={"Authorization": f"Bearer {os.getenv("VIKUNJA_API_TOKEN")}"}) as client:
        yield client


@mcp.tool
def login_as_user(login_form: Login) -> Token | HTTPError:
    with vikunja_client() as client:
        r: Response = client.post("/login", json=login_form.model_dump_json())
        # try:
        r.raise_for_status()
        # except httpx.HTTPStatusError as m:
        #     return HTTPError(
        #         code=m.response.status_code, message=m.response.content.decode()
        #     )
        return r.json()


@mcp.tool
def list_projects(
        search: Annotated[str, Field(description="starts count from 1")] | None = None,
        page: int | None = None,
        per_page: int | None = 50,
        is_archived: Annotated[
            bool, Field(description="If true, also returns all archived projects.")
        ] = False,
        expand: Annotated[
            Literal["permissions", None],
            Field(
                description="If set to permissions, returns the max permission on this project."
            ),
        ] = None,
) -> list[Project]:
    """Returns all or searched projects a user has access to."""
    with vikunja_client() as client:
        r: Response = client.get(
            "/projects",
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
def create_project(project: ProjectIn) -> Project | HTTPError:
    """Creates a new project."""
    print(project)
    project_json = project.model_dump_json()
    with vikunja_client() as client:
        r: Response = client.put("/projects", json=project_json)
        # r.raise_for_status()
        return r.json()


@mcp.tool
def get_project(project_id: int) -> Project:
    """Get a single project."""
    with vikunja_client() as client:
        r: Response = client.get(f"/projects/{project_id}")
        r.raise_for_status()
        return r.json()


@mcp.tool
def update_project(project_id: int, project: Project) -> Project:
    """Update a project."""
    with vikunja_client() as client:
        r: Response = client.post(
            f"/projects/{project_id}", json=project.model_dump_json()
        )
        r.raise_for_status()
        return r.json()


@mcp.tool
def delete_project(project_id: int) -> Dict:
    """Delete a project."""
    with vikunja_client() as client:
        r: Response = client.post(f"/projects/{project_id}")
        r.raise_for_status()
        return r.json()


@mcp.tool
def list_users(
        project_id: int,
        search: str | None = None,
) -> List[User]:
    """List all users in a project."""
    with vikunja_client() as client:
        r: Response = client.get(
            f"/projects/{project_id}/projectusers", params={"search": search}
        )
        r.raise_for_status()
        return r.json()


@mcp.tool
def create_task(project_id: int, task: Task) -> Task:
    """Get recent tasks from a specific list/project."""
    with vikunja_client() as client:
        r: Response = client.put(
            f"/projects/{project_id}/tasks",
            json=task.model_dump_json(exclude_unset=True),
        )
        r.raise_for_status()
        return r.json()


@mcp.tool
def update_task(task_id: int, task: Task) -> Task:  # TODO: There is too many vars
    """Updates a task. This includes marking it as done. Assignees you pass will be updated."""
    with vikunja_client() as client:
        r: Response = client.post(f"/tasks/{task_id}", json=task.model_dump_json())
        r.raise_for_status()
        return r.json()


@mcp.tool
def list_labels(page: int, per_page: int, limit: int) -> List[Label]:
    with vikunja_client() as client:
        r: Response = client.get("/labels", params={"limit": limit})
        r.raise_for_status()
        return r.json()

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
