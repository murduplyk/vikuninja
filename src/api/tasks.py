from httpx import Response, HTTPStatusError

from src.api.vikunja_client import vikunja_client
from src.models.models import Task, TaskIn
from src.models.web import HTTPError
from src.models.searches import SearchTasks


def list_project_tasks(project_id: int, search: SearchTasks) -> list[Task] | HTTPError:
    with vikunja_client() as client:
        r: Response = client.get(
            f"/projects/{project_id}/views/kanban/tasks",
            params={search.model_dump()},
        )
        try:
            r.raise_for_status()
        except HTTPStatusError:
            return HTTPError(code=r.status_code, message=r.json().get("message"))
        return r.json()


def get_task(task_id: int) -> Task | HTTPError:
    with vikunja_client() as client:
        r: Response = client.get(f"/tasks/{task_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError:
            return HTTPError(code=r.status_code, message=r.json().get("message"))
        return r.json()


def create_task(project_id: int, task: TaskIn) -> Task | HTTPError:
    task_json = task.model_dump()
    with vikunja_client() as client:
        r: Response = client.put(f"projects/{project_id}/tasks", json=task_json)
    try:
        r.raise_for_status()
    except HTTPStatusError:
        return HTTPError(code=r.status_code, message=r.json().get("message"))
    else:
        return r.json()


def update_task(task_id: int, task: TaskIn) -> Task | HTTPError:
    current_task = Task.model_validate(get_task(task_id))
    updated_task = current_task.model_copy(update=task.model_dump(exclude_unset=True))
    with vikunja_client() as client:
        r: Response = client.post(
            f"/tasks/{task_id}", json=updated_task.model_dump()
        )
    try:
        r.raise_for_status()
    except HTTPStatusError:
        return HTTPError(code=r.status_code, message=r.json().get("message"))
    r.raise_for_status()
    return r.json()


def delete_task(task_id: int) -> dict | HTTPError:
    with vikunja_client() as client:
        r: Response = client.delete(f"/tasks/{task_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError:
            return HTTPError(code=r.status_code, message=r.json().get("message"))
        return r.json()
