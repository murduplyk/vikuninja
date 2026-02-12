from typing import List

import fastmcp

from src.api.projects import get_project, list_projects, create_project, update_project, delete_project
from src.api.tasks import get_task, list_project_tasks, create_task, update_task
from src.models.models import ProjectIn, Project, Task, TaskIn
from src.models.searches import SearchTasks, SearchProjects
from src.models.web import HTTPError

mcp = fastmcp.FastMCP(name="vikuninja")


@mcp.tool
def tool_list_projects(search: SearchProjects) -> list[Project]:
    """Returns all or searched projects a user has access to."""
    return list_projects(search)


@mcp.tool
def tool_create_project(project: ProjectIn) -> Project | HTTPError:
    """Creates a new project."""
    return create_project(project)


@mcp.tool
def tool_get_project(project_id: int) -> Project | HTTPError:
    """Get a single project."""
    return get_project(project_id)


@mcp.tool
def tool_update_project(
        project_id: int,
        project: ProjectIn
) -> Project | HTTPError:
    """Update a project."""
    return update_project(project_id, project)


@mcp.tool
def tool_delete_project(project_id: int) -> dict:
    """Delete a project."""
    return delete_project(project_id)


@mcp.tool
def tool_list_projects_tasks(
        project_id: int,
        search: SearchTasks | None = None
) -> List[Task] | HTTPError:
    return list_project_tasks(project_id, search)


@mcp.tool
def tool_get_task(task_id: int) -> Task | HTTPError:
    return get_task(task_id)


@mcp.tool
def tool_create_task(project_id: int, task: TaskIn) -> Task:
    return create_task(project_id, task)


@mcp.tool
def tool_update_task(task_id: int, task: Task) -> Task:
    return update_task(task_id, task)
