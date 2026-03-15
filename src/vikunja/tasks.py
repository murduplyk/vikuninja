from httpx import Response

from src.models.models import Task, TaskCreate, TaskUpdate
from src.models.searches import SearchTasks
from src.models.web import HTTPError, PaginatedResponse
from src.vikunja.vikunja_client import vikunja_client, handle_response, get_max_items_per_page


async def list_project_tasks(project_id: int, search: SearchTasks = SearchTasks()) -> PaginatedResponse[
                                                                                          Task] | HTTPError:
    """
    Use this tool to list tasks in a specific project.
    Provide project_id and optional search parameters to filter, sort, and page through tasks.
    """
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            f"/projects/{project_id}/tasks",
            params={**search.model_dump(exclude_unset=True), "per_page": per_page},
        )
        response = handle_response(r, Task)
        return response


async def list_tasks(search: SearchTasks = SearchTasks()) -> PaginatedResponse[Task] | HTTPError:
    """
    Use this tool to list tasks that user has access to.
    Provide optional search parameters to search, sort, and page through tasks.
    """
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            f"/tasks",
            params={**search.model_dump(exclude_unset=True), "per_page": per_page},
        )
        response = handle_response(r, Task)
        return response


async def get_task(task_id: int) -> Task | HTTPError:
    """
    Use this tool to fetch one task by task_id.
    Call it before updating a task or when the user asks for task details.
    """
    async with vikunja_client() as client:
        r: Response = await client.get(f"/tasks/{task_id}")
        return handle_response(r, Task)


async def create_task(project_id: int, task: TaskCreate) -> Task | HTTPError:
    """
    Use this tool to create a task in a project.
    Provide project_id and a task object with required title plus optional fields
    like description, dates, assignees, priority, reminders, and status.
    """
    task_json = task.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put(f"projects/{project_id}/tasks", json=task_json)
    return handle_response(r, Task)


async def update_task(task_id: int, task: TaskUpdate) -> Task | HTTPError:
    """
    Use this tool to update an existing task by task_id.
    Provide a task patch with only fields that should change,
    including: title, description, dates, assignees, priority, reminders, and completion state.
    """
    unvalidated_current_task = await get_task(task_id)
    if isinstance(unvalidated_current_task, HTTPError):
        return unvalidated_current_task
    current_task = Task.model_validate(unvalidated_current_task)
    updated_task = current_task.model_copy(update=task.model_dump(exclude_unset=True))
    async with vikunja_client() as client:
        r: Response = await client.post(
            f"/tasks/{task_id}", json=updated_task.model_dump()
        )
    return handle_response(r, Task)


async def delete_task(task_id: int) -> dict | HTTPError:
    """
    Use this tool to delete a task by task_id.
    This removes the task from its project.
    """
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/tasks/{task_id}")
        return handle_response(r)
