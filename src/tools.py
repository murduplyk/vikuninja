from typing import Annotated, Literal, Dict, List

import httpx
from pydantic import Field

from src.models.models import Project
from src.my_models import ProjectIn, User, TaskIn, Task, Labels


class ClientVikuninja:
    # mcp: FastMCP[FastMCPTransport]
    vikunja_url: str
    token: str

    def __init__(self, vikunja_url: str, token: str):

        self.vikunja_url = f"{vikunja_url.rstrip("/")}/api/v1"
        self.token = token

    _httpx_session: httpx.AsyncClient | None = None
    
    @property
    def session(self) -> httpx.AsyncClient:
        if self._httpx_session is None:
            self._httpx_session = httpx.AsyncClient(
                base_url=self.vikunja_url,
                headers={"Authorization": f"Bearer {self.token}"},
            )
        return self._httpx_session

    async def close(self):
        await self._httpx_session.aclose()

    # @mcp.tool
    async def list_projects(
        self,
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
        r = await self.session.get(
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

    async def create_project(self, project: Project) -> Project:
        """Creates a new project."""
        project_json = project.model_dump_json(exclude_unset=True)
        # payload = json.dumps({"project": project_json})
        r = await self.session.put("/projects", json=project_json)
        # r.raise_for_status()
        return r.json()

    async def get_project(self, project_id: int) -> ProjectIn:
        """Get a single project."""
        r = await self.session.get(f"/projects/{project_id}")
        r.raise_for_status()
        return r.json()


    async def update_project(self, project_id: int, project: ProjectIn
    ) -> ProjectIn:
        """Update a project."""
        r = await self.session.post(
            f"/projects/{project_id}", json=project.model_dump_json()
        )
        r.raise_for_status()
        return r.json()


    async def delete_project(self, project_id: int) -> Dict:
        """Delete a project."""
        r = await self.session.post(f"/projects/{project_id}")
        r.raise_for_status()
        return r.json()


    async def list_users(
        self,
        project_id: int,
        search: str | None = None,
    ) -> List[User]:
        """List all users in a project."""
        r = await self.session.get(
            f"/projects/{project_id}/projectusers", params={"search": search}
        )
        r.raise_for_status()
        return r.json()


    async def create_task(
        self, project_id: int, task: TaskIn
    ) -> Task:
        """Get recent tasks from a specific list/project."""
        r = await self.session.put(
            f"/projects/{project_id}/tasks", json=task.model_dump_json(exclude_unset=True)
        )
        r.raise_for_status()
        return r.json()


    async def update_task(
        self, task_id: int, task: Task
    ) -> Task:  # TODO: There is too many vars
        """Updates a task. This includes marking it as done. Assignees you pass will be updated."""
        r = await self.session.post(f"/tasks/{task_id}", json=task.model_dump_json())
        r.raise_for_status()
        return r.json()


    async def list_labels(
        self, page: int, per_page: int, limit: int
    ) -> List[Labels]:
        r = await self.session.get("/labels", params={"limit": limit})
        r.raise_for_status()
        return r.json()


# @mcp.tool
# async def list_tasks(project_id: int, search: Search | None = None) -> List[Task]:
#     """Return all tasks in a project."""
#     r = await client.get(f"/projects/{project_id}/tasks", params={**search})
#     r.raise_for_status()
#     return r.json()


# TODO: all functions below isn't done
# @mcp.tool
# async def get_vikunja_task(task_id: int) -> Dict:
#     """Fetch details of a single task."""
#     r = await client.get(f"/tasks/{task_id}")
#     r.raise_for_status()
#     return r.json()
#
#
# @mcp.tool
# async def complete_vikunja_task(task_id: int) -> str:
#     """Mark a task as done."""
#     r = await client.post(f"/tasks/{task_id}/done")
#     r.raise_for_status()
#     return "Task completed!"
