from httpx import Response

from fastmcp import FastMCP
from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import ProjectCreate, Project, ProjectUpdate
from src.models.searches import SearchProjects
from src.models.web import HTTPError, PaginatedResponse

mcp = FastMCP(name="vikuninja-projects")


@mcp.tool(
    tags={"projects"},
)
async def get_project(project_id: int) -> Project | HTTPError:
    """
    Use this tool to fetch one project by project_id.
    Call it to review the current project state before applying updates or making decisions.
    """
    async with vikunja_client() as client:
        r: Response = await client.get(f"/projects/{project_id}")
        return handle_response(r)


@mcp.tool(
    tags={"projects"},
)
async def list_projects(search: SearchProjects = SearchProjects()) -> PaginatedResponse[Project] | HTTPError:
    """
    Use this tool to list projects in the workspace.
    Call it first when you need to find a project before reading, updating, or creating related tasks.
    """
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


@mcp.tool(
    tags={"projects"},
)
async def create_project(project: ProjectCreate) -> Project | HTTPError:
    """
    Use this tool to create a new project.
    Provide the project object with the desired title and optional metadata
    such as description, color, identifier, and parent project.
    """
    project_json = project.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put("/projects", json=project_json)
    return handle_response(r)


@mcp.tool(
    tags={"projects"},
)
async def update_project(project_id: int, project: ProjectUpdate) -> Project | HTTPError:
    """
    Use this tool to update an existing project by project_id.
    Provide only fields that need to change, such as title, description, color, identifier, or parent project.
    """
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


@mcp.tool(
    tags={"projects"},
)
async def delete_project(project_id: int) -> dict | HTTPError:
    """
    Use this tool to delete a project by project_id.
    This removes the project from the workspace.
    """
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/projects/{project_id}")
        return handle_response(r)
