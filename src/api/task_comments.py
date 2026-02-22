from httpx import Response

from fastmcp import FastMCP
from src.api.vikunja_client import vikunja_client, handle_response, get_max_items_per_page
from src.models.models import TaskComment, TaskCommentCreate, TaskCommentUpdate
from src.models.web import HTTPError, PaginatedResponse

mcp = FastMCP(name="vikuninja-comments")


@mcp.tool(
    tags={"comments"},
)
async def list_task_comments(task_id: int) -> PaginatedResponse[TaskComment] | HTTPError:
    """
    Use this tool to list comments for a task.
    Provide task_id to review existing discussion before adding or updating comments.
    """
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


@mcp.tool(
    tags={"comments"},
)
async def get_task_comment(task_id: int, comment_id: int) -> TaskComment | HTTPError:
    """Use this tool to fetch one comment from a task thread by task_id and comment_id."""
    async with vikunja_client() as client:
        r: Response = await client.get(f"/tasks/{task_id}/comments/{comment_id}")
        return handle_response(r)


@mcp.tool(
    tags={"comments"},
)
async def create_task_comment(task_id: int, comment: TaskCommentCreate) -> TaskComment | HTTPError:
    """
    Use this tool to create a new comment on a task.
    Provide task_id and the comment text payload.
    """
    async with vikunja_client() as client:
        r: Response = await client.put(
            f"/tasks/{task_id}/comments",
            json=comment.model_dump(exclude_unset=True),
        )
    return handle_response(r)


@mcp.tool(
    tags={"comments"},
)
async def update_task_comment(
    task_id: int,
    comment_id: int,
    comment: TaskCommentUpdate,
) -> TaskComment | HTTPError:
    """
    Use this tool to update an existing task comment.
    Provide task_id, comment_id, and the new comment text.
    """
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


@mcp.tool(
    tags={"comments"},
)
async def delete_task_comment(task_id: int, comment_id: int) -> dict | HTTPError:
    """Use this tool to delete a comment from a task thread by task_id and comment_id."""
    async with vikunja_client() as client:
        r: Response = await client.delete(f"/tasks/{task_id}/comments/{comment_id}")
        return handle_response(r)
