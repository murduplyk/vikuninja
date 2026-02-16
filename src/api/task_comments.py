from httpx import Response

from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import TaskComment, TaskCommentCreate, TaskCommentUpdate
from src.models.web import HTTPError, PaginatedResponse


async def list_task_comments(task_id: int) -> PaginatedResponse[TaskComment] | HTTPError:
    per_page = await get_max_items_per_page()
    async with vikunja_client() as client:
        r: Response = await client.get(
            f"/tasks/{task_id}/comments",
            params={"per_page": per_page},
        )
        response = handle_response(r)
        if isinstance(response, PaginatedResponse):
            return PaginatedResponse[TaskComment](
                items=response.items,
                total_pages=response.total_pages,
            )
        return response


async def get_task_comment(task_id: int, comment_id: int) -> TaskComment | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.get(f"/tasks/{task_id}/comments/{comment_id}")
        return handle_response(r)


async def create_task_comment(task_id: int, comment: TaskCommentCreate) -> TaskComment | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.put(
            f"/tasks/{task_id}/comments",
            json=comment.model_dump(exclude_unset=True),
        )
    return handle_response(r)


async def update_task_comment(
    task_id: int,
    comment_id: int,
    comment: TaskCommentUpdate,
) -> TaskComment | HTTPError:
    unvalidated_current_comment = await get_task_comment(task_id, comment_id)
    if isinstance(unvalidated_current_comment, HTTPError):
        return unvalidated_current_comment
    current_comment = TaskComment.model_validate(unvalidated_current_comment)
    updated_comment = current_comment.model_copy(
        update=comment.model_dump(exclude_unset=True)
    )
    async with vikunja_client() as client:
        r: Response = await client.post(
            f"/tasks/{task_id}/comments/{comment_id}",
            json=updated_comment.model_dump(),
        )
    return handle_response(r)


async def delete_task_comment(task_id: int, comment_id: int) -> dict | HTTPError:
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/tasks/{task_id}/comments/{comment_id}")
        return handle_response(r)
