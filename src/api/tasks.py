from httpx import Response, HTTPStatusError

from src.api.vikunja_client import vikunja_client
from src.models.models import ProjectIn, Project
from src.models.web import HTTPError


def get_task(task_id: int) -> Project | HTTPError:
    with vikunja_client() as client:
        r: Response = client.get(f"/tasks/{task_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError as m:
            return HTTPError(code=r.status_code, message=str(m))
        return r.json()

def list_tasks(search: str, page: int, per_page: int, is_archived: bool, expand: str) -> list[Project]:
    with vikunja_client() as client:
        r: Response = client.get(
            "/tasks",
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

def create_task(task: ProjectIn) -> Project | HTTPError:
    task_json = task.model_dump()
    with vikunja_client() as client:
        r: Response = client.put("/tasks", json=task_json)
    try:
        r.raise_for_status()
    except HTTPStatusError as m:
        return HTTPError(code=r.status_code, message=str(m))
    else:
        return r.json()

def update_task(task_id: int, task: ProjectIn) -> Project | HTTPError:
    current_task = Project.model_validate(get_task(task_id))
    updated_task = current_task.model_copy(update=task.model_dump(exclude_unset=True))
    with vikunja_client() as client:
        r: Response = client.post(
            f"/tasks/{task_id}", json=updated_task.model_dump()
        )
    try:
        r.raise_for_status()
    except HTTPStatusError as m:
        return HTTPError(code=r.status_code, message=str(m))
    r.raise_for_status()
    return r.json()

def delete_task(task_id: int) -> dict | HTTPError:
    with vikunja_client() as client:
        r: Response = client.delete(f"/tasks/{task_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError as m:
            if r.status_code != 404:
                return HTTPError(code=r.status_code, message=str(m))
        return r.json()
# TODO better error handling, and see how it must be done in fastMCP