from enum import Enum

from pydantic import BaseModel, Field


class SearchBase(BaseModel):
    s: str | None = Field("", description="Search string")
    page: int = Field(1, description="Page number, count starts from 1")
    per_page: int = Field(50, description="Number of items per page, 50 max by default server settings")


class ExpandProjects(str, Enum):
    permissions = "permissions"


class SearchProjects(SearchBase):
    is_archived: bool = Field(False, description="If true, also returns all archived projects.")
    expand: list[ExpandProjects] | ExpandProjects | None = Field(
        None,
        description="If set to `permissions`, "
                    " the max permission the current user has on project, will be present in the response."
    )


class SortBy(str, Enum):
    id = "id"
    title = "title"
    description = "description"
    done = "done"
    done_at = "done_at"
    due_date = "due_date"
    created_by_id = "created_by_id"
    project_id = "project_id"
    repeat_after = "repeat_after"
    priority = "priority"
    start_date = "start_date"
    end_date = "end_date"
    hex_color = "hex_color"
    percent_done = "percent_done"
    uid = "uid"
    created = "created"
    updated = "updated"


class OrderBy(str, Enum):
    asc = "asc"
    desc = "desc"


class ExpandTasks(str, Enum):
    subtasks = "subtasks"
    buckets = "buckets"
    reactions = "reactions"
    comments = "comments"


class SearchTasks(SearchBase):
    sort_by: SortBy = Field(SortBy.id, description="The sorting parameter")
    order_by: OrderBy = Field(OrderBy.asc, description="The ordering parameter")
    expand: list[ExpandTasks] | ExpandTasks | None = Field(
        None,
        description="If set to `subtasks`, all subtasks will be present in the response. "
                    "If set to `buckets`, the buckets of each task will be present in the response. "
                    "If set to `reactions`, the reactions of each task will be present in the response. "
                    "If set to `comments`, the first 50 comments of each task will be present in the response."
                    "You can set this multiple times with different values."
    )
