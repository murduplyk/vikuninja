from httpx import Response, HTTPStatusError

from src.api.vikunja_client import vikunja_client
from src.models.models import ProjectIn, Project
from src.models.web import HTTPError


def get_project(project_id: int) -> Project | HTTPError:
    with vikunja_client() as client:
        r: Response = client.get(f"/projects/{project_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError as m:
            return HTTPError(code=r.status_code, message=str(m))
        return r.json()

def list_projects(search: str, page: int, per_page: int, is_archived: bool, expand: str) -> list[Project]:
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

def create_project(project: ProjectIn) -> Project | HTTPError:
    project_json = project.model_dump()
    with vikunja_client() as client:
        r: Response = client.put("/projects", json=project_json)
    try:
        r.raise_for_status()
    except HTTPStatusError as m:
        return HTTPError(code=r.status_code, message=str(m))
    else:
        return r.json()

def update_project(project_id: int, project: ProjectIn) -> Project | HTTPError:
    current_project = Project.model_validate(get_project(project_id))
    updated_project = current_project.model_copy(update=project.model_dump(exclude_unset=True))
    with vikunja_client() as client:
        r: Response = client.post(
            f"/projects/{project_id}", json=updated_project.model_dump()
        )
    try:
        r.raise_for_status()
    except HTTPStatusError as m:
        return HTTPError(code=r.status_code, message=str(m))
    r.raise_for_status()
    return r.json()

def delete_project(project_id: int) -> dict | HTTPError:
    with vikunja_client() as client:
        r: Response = client.delete(f"/projects/{project_id}")
        try:
            r.raise_for_status()
        except HTTPStatusError as m:
            if r.status_code != 404:
                return HTTPError(code=r.status_code, message=str(m))
        return r.json()
# TODO better error handling, and see how it must be done in fastMCP