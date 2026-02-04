from datetime import datetime
from enum import Enum, IntEnum
from typing import Annotated, Any, Literal, Optional

from pydantic import BaseModel, Field, StringConstraints


# class Filter:
#     pass
#
#
# class Search(BaseModel):
#     search: Annotated[str, Field(serialization_alias="s")] | None
#     page: int | None
#     per_page: int | None
#     sort_by: (
#         Literal[
#             "id",
#             "title",
#             "description",
#             "done",
#             "done_at",
#             "due_date",
#             "end_date",
#             "created_by_id",
#             "project_id",
#             "repeat_after",
#             "priority",
#             "start_date",
#             "end_date",
#             "hex_color",
#             "percent_done",
#             "uid",
#             "created",
#             "updated",
#         ]
#         | None
#     )
#     order_by: Literal["asc", "desc"] | None
#     filter: Filter | None
#     filter_timezone: datetime | None
#     filter_include_nulls: bool | None
#     expand: Literal["subtasks", "buckets", "reactions", "comments"] | None


class TaskAttachment(BaseModel):
    pass


class Bucket(BaseModel):
    pass


class Labels(BaseModel):
    pass


class TaskReminder(BaseModel):
    pass


class Subscription(BaseModel):
    created: str
    entity: int = 0
    entity_id: int = 0
    id: int = 0


class TaskComment(BaseModel):
    pass


class Permission(IntEnum):
    READ = 0
    WRITE = 1
    ADMIN = 2


class User(BaseModel):
    created: str
    email: str
    id: int = 0
    name: str
    updated: str
    username: str


class Task(BaseModel):
    assignees: Annotated[
        list[User | None], Field(description="users who are assigned to this task")
    ]
    attachments: list[TaskAttachment | None]
    bucket_id: Annotated[
        int | None,
        Field(
            description="Can be used to move a task between buckets. "
            "In that case, the new bucket must be in the same view as the old one."
        ),
    ]
    buckets: Annotated[
        list[Bucket | None],
        Field(
            description="Only present when fetching tasks with the expand parameter set to buckets."
        ),
    ]
    comment_count: Annotated[
        int | None,
        Field(
            description="Only present when fetching tasks with the expand parameter set to comment_count."
        ),
    ]
    # cover_image_attachment_id : int
    created: datetime  # exclude on create & change
    created_by: User
    description: str | None = None
    title: str
    done: bool = False
    done_at: datetime | None = None
    due_date: datetime | None = None
    end_date: datetime | None = None
    hex_color: Annotated[str, StringConstraints(max_length=7)]
    project_id: int  # or list_id, depending on your setup
    id: int | None
    identifier: str | None
    index: int | None
    is_favorite: bool | None
    is_unread: bool | None
    labels: list[Labels | None]
    percent_done: bool | None
    position: bool | None
    priority: int | None
    project_id: int | None
    reactions: Any
    related_tasks: Any
    reminders: list[TaskReminder | None]
    repeat_after: int | None
    repeat_mode: Literal[0, 1, 2]
    start_date: datetime | None
    subscription: Subscription | None
    updated: datetime


class TaskIn(BaseModel):
    title: str
    description: str | None
    assignees: Annotated[
        list[User | None], Field(description="users who are assigned to this task")
    ]
    done: bool = False
    due_date: datetime | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    repeat_after: int | None = None
    repeat_mode: Literal[0, 1, 2]
    reminders: list[TaskReminder | None] = []
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None
    is_favorite: bool = False
    labels: list[Labels | None] = []
    priority: int | None = 5
    related_tasks: Any  # idk what to expect


class ProjectIn(BaseModel):
    title: str
    description: Optional[str]
    parent_project_id: Optional[int]
    # hex_color: Optional[str] = StringConstraints(max_length=7)
    # identifier: Optional[str] = StringConstraints(min_length=0, max_length=10)
    # max_permission: Permission
