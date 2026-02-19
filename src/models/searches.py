from typing import Literal

from pydantic import BaseModel, Field


class SearchBase(BaseModel):
    s: str | None = Field("", description="Search string")
    page: int = Field(1, description="Page number, count starts from 1")


ExpandProjects = Literal["permissions"]


class SearchProjects(SearchBase):
    is_archived: bool = Field(False, description="If true, also returns all archived projects.")
    expand: list[ExpandProjects] | ExpandProjects | None = Field(
        None,
        description="If set to `permissions`, "
                    " the max permission the current user has on project, will be present in the response."
    )


SortBy = Literal[
    "id",
    "title",
    "description",
    "done",
    "done_at",
    "due_date",
    "created_by_id",
    "project_id",
    "repeat_after",
    "priority",
    "start_date",
    "end_date",
    "hex_color",
    "percent_done",
    "uid",
    "created",
    "updated",
]


OrderBy = Literal["asc", "desc"]


ExpandTasks = Literal["subtasks", "buckets", "reactions", "comments"]


class SearchTasks(SearchBase):
    sort_by: SortBy = Field("id", description="The sorting parameter")
    order_by: OrderBy = Field("asc", description="The ordering parameter")
    expand: list[ExpandTasks] | ExpandTasks | None = Field(
        None,
        description="If set to `subtasks`, all subtasks will be present in the response. "
                    "If set to `buckets`, the buckets of each task will be present in the response. "
                    "If set to `reactions`, the reactions of each task will be present in the response. "
                    "If set to `comments`, the first 50 comments of each task will be present in the response."
                    "You can set this multiple times with different values."
    )
