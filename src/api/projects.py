from httpx import Response

from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import ProjectCreate, Project, ProjectUpdate
from src.models.searches import SearchProjects
from src.models.web import HTTPError, PaginatedResponse


async def get_project(project_id: int) -> Project | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.get(f"/projects/{project_id}")
        return handle_response(r)


async def list_projects(search: SearchProjects = SearchProjects()) -> PaginatedResponse[Project] | HTTPError:
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            "/projects",
            params={**search.model_dump(), "per_page": per_page},
        )
        response = handle_response(r)
        if isinstance(response, PaginatedResponse):
            return PaginatedResponse[Project](
                items=response.items,
                total_pages=response.total_pages,
            )
        return response


async def create_project(project: ProjectCreate) -> Project | HTTPError:
    project_json = project.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put("/projects", json=project_json)
    return handle_response(r)

async def update_project(project_id: int, project: ProjectUpdate) -> Project | HTTPError:
    unvalidated_current_project = await get_project(project_id)
    if isinstance(unvalidated_current_project, HTTPError):
        return unvalidated_current_project
    current_project = Project.model_validate(unvalidated_current_project)
    updated_project = current_project.model_copy(update=project.model_dump(exclude_unset=True))
    async with vikunja_client() as client:
        r: Response = await client.post(
            f"/projects/{project_id}", json=updated_project.model_dump()
        )
    return handle_response(r)


async def delete_project(project_id: int) -> dict | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/projects/{project_id}")
        return handle_response(r)
