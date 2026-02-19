from httpx import Response

from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import Label, LabelCreate, LabelTask, LabelUpdate
from src.models.searches import SearchBase
from src.models.web import HTTPError, PaginatedResponse


async def get_label(label_id: int) -> Label | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.get(f"/labels/{label_id}")
        return handle_response(r)


async def list_users_labels(search: SearchBase = SearchBase()) -> PaginatedResponse[Label] | HTTPError:
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            "/labels",
            params={**search.model_dump(), "per_page": per_page},
        )
        response = handle_response(r)
        return PaginatedResponse[Label](
            items=response.items,
            total_pages=response.total_pages,
        )


async def list_task_labels(task_id: int, search: SearchBase = SearchBase()) -> PaginatedResponse[Label] | HTTPError:
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            f"/tasks/{task_id}/labels",
            params={**search.model_dump(), "per_page": per_page},
        )
        response = handle_response(r)
        return PaginatedResponse[Label](
            items=response.items,
            total_pages=response.total_pages,
        )


async def create_label(label: LabelCreate) -> Label | HTTPError:
    label_json = label.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put("/labels", json=label_json)
    return handle_response(r)


async def update_label(label_id: int, label: LabelUpdate) -> Label | HTTPError:
    unvalidated_current_label = await get_label(label_id)
    if isinstance(unvalidated_current_label, HTTPError):
        return unvalidated_current_label
    current_label = Label.model_validate(unvalidated_current_label)
    updated_label = current_label.model_copy(update=label.model_dump(exclude_unset=True))
    async with vikunja_client() as client:
        r: Response = await client.post(
            f"/labels/{label_id}", json=updated_label.model_dump()
        )
    return handle_response(r)


async def delete_label(label_id: int) -> dict | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/labels/{label_id}")
        return handle_response(r)


async def add_task_label(task_id: int, label_id: int) -> LabelTask | HTTPError:
    # label_json = label_id.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put(f"/tasks/{task_id}/labels", json={"label_id": label_id})
        return handle_response(r)


async def remove_task_label(task_id: int, label_id: int) -> dict | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/tasks/{task_id}/labels/{label_id}")
        return handle_response(r)
