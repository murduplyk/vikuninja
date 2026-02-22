from httpx import Response

from fastmcp import FastMCP
from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import Label, LabelCreate, LabelTask, LabelUpdate
from src.models.searches import SearchBase
from src.models.web import HTTPError, PaginatedResponse

mcp = FastMCP(name="vikuninja-labels")


@mcp.tool(
    tags={"labels"},
)
async def get_label(label_id: int) -> Label | HTTPError:
    """Use this tool to fetch one label by label_id, including its current title, color, and description."""
    async with vikunja_client() as client:
        r: Response = await client.get(f"/labels/{label_id}")
        return handle_response(r)


@mcp.tool(
    tags={"labels"},
)
async def list_users_labels(search: SearchBase = SearchBase()) -> PaginatedResponse[Label] | HTTPError:
    """
    Use this tool to list labels available to the current user.
    Optionally pass search and page parameters to narrow results.
    """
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


@mcp.tool(
    tags={"labels"},
)
async def create_label(label: LabelCreate) -> Label | HTTPError:
    """
    Use this tool to create a label.
    Provide title and optional description and hex color.
    """
    label_json = label.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put("/labels", json=label_json)
    return handle_response(r)


@mcp.tool(
    tags={"labels"},
)
async def update_label(label_id: int, label: LabelUpdate) -> Label | HTTPError:
    """
    Use this tool to update a label by label_id.
    Provide only the label fields that should change, such as title, description, or hex color.
    """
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


@mcp.tool(
    tags={"labels"},
)
async def delete_label(label_id: int) -> dict | HTTPError:
    """Use this tool to delete a label by label_id."""
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/labels/{label_id}")
        return handle_response(r)


@mcp.tool(
    tags={"labels"},
)
async def add_label_to_task(task_id: int, label_id: int) -> LabelTask | HTTPError:
    """
    Use this tool to attach an existing label to a task.
    Provide task_id and a label payload containing label_id.
    """
    # label_json = label_id.model_dump()
    async with vikunja_client() as client:
        r: Response = await client.put(f"/tasks/{task_id}/labels", json={"label_id": label_id})
        return handle_response(r)


@mcp.tool(
    tags={"labels"},
)
async def remove_label_from_task(task_id: int, label_id: int) -> dict | HTTPError:
    """
    Use this tool to remove a label from a task.
    Provide task_id and label_id.
    """
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/tasks/{task_id}/labels/{label_id}")
        return handle_response(r)
