from __future__ import annotations

from datetime import datetime
from enum import IntEnum, Enum
from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints, RootModel

from src.models.user import User
from src.models.files import File


class Permission(IntEnum):
    PermissionRead = 0
    PermissionWrite = 1
    PermissionAdmin = 2


class BucketConfigurationMode(str, Enum):
    none = "none"
    manual = "manual"
    filter = "filter"
    manual_1 = "manual"


class ViewKind(str, Enum):
    list = "list"
    gantt = "gantt"
    table = "table"
    kanban = "kanban"


class ReminderRelation(str, Enum):
    ReminderRelationDueDate = "due_date"
    ReminderRelationStartDate = "start_date"
    ReminderRelationEndDate = "end_date"


class Subscription(BaseModel):
    created: str | None = Field(
        None,
        description="A timestamp when this subscription was created. You cannot change this value.",
    )
    entity: int | None = None
    entity_id: int | None = Field(
        None, description="The id of the entity to subscribe to."
    )
    id: int | None = Field(None, description="The numeric ID of the subscription")


class TaskCollection(BaseModel):
    filter: str | None = Field(
        None,
        description="The filter query to match tasks by. "
                    "Check out https://vikunja.io/docs/filters for a full explanation.",
    )
    filter_include_nulls: bool | None = Field(
        None, description="If set to true, the result will also include null values"
    )
    order_by: list[str] | None = Field(
        None,
        description="The query parameter to order the items by. "
                    "This can be either asc or desc, with asc being the default.",
    )
    s: str | None = None
    sort_by: list[str] | None = Field(
        None,
        description="The query parameter to sort by. "
                    "This is for ex. done, priority, etc.",
    )


class TaskReminder(BaseModel):
    relative_period: int | None = Field(
        None,
        description="A period in seconds relative to another date argument. "
                    "Negative values mean the reminder triggers before the date. "
                    "Default: 0, tiggers when RelativeTo is due.",
    )
    relative_to: ReminderRelation | None = Field(
        None,
        description="The name of the date field to which the relative period refers to.",
    )
    reminder: str | None = Field(
        None,
        description="The absolute time when the user wants to be reminded of the task.",
    )


class TaskRepeatMode(IntEnum):
    TaskRepeatModeDefault = 0
    TaskRepeatModeMonth = 1
    TaskRepeatModeFromCurrentDate = 2


class LabelCreate(BaseModel):
    description: str | None = Field(None, description="The label description.")
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        None, description="The color this label has in hex format."
    )
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] | None = Field(
        None,
        description="The title of the label. "
                    "You'll see this one on tasks associated with it.",
    )

class LabelUpdate(LabelCreate):
    pass


class LabelTask(BaseModel):
    created: str | None = Field(
        None,
        description="A timestamp when this task-label relation was created. You cannot change this value.",
    )
    label_id: int = Field(
        description="The label id you want to associate with a task."
    )


class Label(LabelCreate):
    created: str | None = Field(
        None,
        description="A timestamp when this label was created. "
                    "You cannot change this value.",
    )
    created_by: User | None = Field(
        default_factory=User, description="The user who created this label"
    )
    id: int | None = Field(None, description="The unique, numeric id of this label.")
    updated: str | None = Field(
        None,
        description="A timestamp when this label was last updated. "
                    "You cannot change this value.",
    )


class ProjectViewBucketConfiguration(BaseModel):
    filter: TaskCollection = Field(default_factory=TaskCollection)
    title: str | None = None


class ReactionMap(RootModel[dict[str, list[User]]]):
    root: dict[str, list[User]]


class TaskAttachment(BaseModel):
    created: str | None = None
    created_by: User | None = None
    file: File | None = None
    id: int | None = None
    task_id: int | None = None


class TaskComment(BaseModel):
    author: User | None = None
    comment: str | None = None
    created: str | None = None
    id: int | None = None
    reactions: ReactionMap | None = None
    updated: str | None = None


class TaskCommentCreate(BaseModel):
    comment: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="The text content of the task comment."
    )


class TaskCommentUpdate(BaseModel):
    comment: Annotated[str, StringConstraints(min_length=1)] | None = Field(
        None, description="The text content of the task comment."
    )


class ProjectView(BaseModel):
    bucket_configuration: list[ProjectViewBucketConfiguration] | None = Field(
        default_factory=lambda: [ProjectViewBucketConfiguration()],
        description="When the bucket configuration mode is not `manual`, this field holds the options of that configuration.",
    )
    bucket_configuration_mode: BucketConfigurationMode = Field(
        BucketConfigurationMode.none,
        description="The bucket configuration mode. Can be `none`, `manual` or `filter`. `manual` allows to move tasks between buckets as you normally would. `filter` creates buckets based on a filter for each bucket.",
    )
    created: str | None = Field(
        None,
        description="A timestamp when this reaction was created. You cannot change this value.",
    )
    default_bucket_id: int | None = Field(
        None,
        description="The ID of the bucket where new tasks without a bucket are added to. By default, this is the leftmost bucket in a view.",
    )
    done_bucket_id: int | None = Field(
        None,
        description="If tasks are moved to the done bucket, they are marked as done. If they are marked as done individually, they are moved into the done bucket.",
    )
    filter: TaskCollection | None = Field(
        default_factory=TaskCollection,
        description="The filter query to match tasks by. Check out https://vikunja.io/docs/filters for a full explanation.",
    )
    id: int | None = Field(None, description="The unique numeric id of this view")
    position: float | None = Field(
        None,
        description="The position of this view in the list. The list of all views will be sorted by this parameter.",
    )
    project_id: int | None = Field(None, description="The project this view belongs to")
    title: str | None = Field(None, description="The title of this view")
    updated: str | None = Field(
        None,
        description="A timestamp when this view was updated. You cannot change this value.",
    )
    view_kind: ViewKind = Field(
        ViewKind.list,
        description="The kind of this view. Can be `list`, `gantt`, `table` or `kanban`.",
    )


class ProjectBase(BaseModel):
    description: str | None = Field(default="", description="The description of the project.")
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        default="", description="The hex color of this project, without # symbol."
    )
    identifier: Annotated[str, StringConstraints(min_length=0, max_length=10)] | None = Field(
        default="",
        description="The unique project short identifier. Used to build task identifiers.",
    )
    parent_project_id: int | None = 0


class ProjectCreate(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] = Field(
        description="The title of the project. You'll see this in the overview."
    )


class ProjectUpdate(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] | None = Field(
        None, description="The title of the project. You'll see this in the overview."
    )


class Project(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] = Field(
        description="The title of the project. You'll see this in the overview."
    )
    background_blur_hash: str | None = Field(
        default="",
        description="Contains a very small version of the project background to use as a blurry preview until the actual background is loaded. Check out https://blurha.sh/ to learn how it works.",
    )
    background_information: dict[str, Any] | None = Field(
        None,
        description="Holds extra information about the background set since some background providers require attribution or similar. If not null, the background can be accessed at /projects/{projectID}/background",
    )
    created: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="A timestamp when this project was created. You cannot change this value.",
    )
    id: int | None = Field(default=0, description="The unique, numeric id of this project.")
    is_archived: bool | None = Field(default=False, description="Whether a project is archived.")
    is_favorite: bool | None = Field(
        default=False,
        description="True if a project is a favorite. Favorite projects show up in a separate parent project. This value depends on the user making the call to the api.",
    )
    max_permission: Permission | None = None
    owner: User | None = Field(
        default=None, description="The user who created this project."
    )
    position: float | None = Field(
        0,
        description="The position this project has when querying all projects. See the tasks.position property on how to use this.",
    )
    subscription: Subscription = Field(
        default=None,
        description="The subscription status for the user reading this project. You can only read this property, use the subscription endpoints to modify it.\nWill only returned when retreiving one project.",
    )
    updated: str | None = Field(
        None,
        description="A timestamp when this project was last updated. You cannot change this value.",
    )
    views: list[ProjectView] = Field(default=[], description="A list of all views this project belongs to.")


class Bucket(BaseModel):
    count: int | None = Field(
        None, description="The number of tasks currently in this bucket"
    )
    created: str | None = Field(
        None,
        description="A timestamp when this bucket was created. You cannot change this value.",
    )
    created_by: User | None = Field(
        None, description="The user who initially created the bucket."
    )
    id: int | None = Field(None, description="The unique, numeric id of this bucket.")
    limit: Annotated[int, Field(ge=0)] | None = Field(
        None, description="How many tasks can be at the same time on this board max"
    )
    position: float | None = Field(
        None,
        description="The position this bucket has when querying all buckets. See the tasks.position property on how to use this.",
    )
    project_view_id: int | None = Field(
        None, description="The project view this bucket belongs to."
    )
    tasks: list[Task] | None = Field(
        None, description="All tasks which belong to this bucket."
    )
    title: Annotated[str, StringConstraints(min_length=1)] | None = Field(
        None, description="The title of this bucket."
    )
    updated: str | None = Field(
        None,
        description="A timestamp when this bucket was last updated. You cannot change this value.",
    )


class TaskBase(BaseModel):
    description: str | None = Field(None, description="The task description.")
    done: bool | None = Field(None, description="Whether a task is done or not.")
    priority: int | None = Field(None,
                                 ge=0, le=5,
                                 description="The task priority. "
                                             "It is possible to sort by this later. "
                                             "0: Unset, "
                                             "1: Low, "
                                             "2: Medium, "
                                             "3: High, "
                                             "4: Urgent, "
                                             "5: DO NOW."
                                 )
    assignees: list[User] | None = Field(
        None, description="An array of users who are assigned to this task"
    )
    due_date: str | None = Field(None, description="The time when the task is due.")
    start_date: str | None = Field(None, description="When this task starts.")
    end_date: str | None = Field(None, description="When this task ends.")

    repeat_after: int | None = Field(
        None,
        description="An amount in seconds this task repeats itself. "
                    "If this is set, when marking the task as done, "
                    "it will mark itself as \"undone\" and then increase all remindes and the due date by its amount.",
    )
    repeat_mode: TaskRepeatMode | None = Field(
        None,
        description="Can have three possible values which will trigger when the task is marked as done: "
                    "0 = repeats after the amount specified in repeat_after, "
                    "1 = repeats all dates each months (ignoring repeat_after), "
                    "3 = repeats from the current date rather than the last set date.",
    )
    reminders: list[TaskReminder] | None = Field(
        None, description="An array of reminders that are associated with this task."
    )
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        None, description="The task color in hex"
    )
    percent_done: float | None = Field(
        None, description="Determines how far a task is left from being done",
        examples=["0.10", "0.20", "0.30", "0.40", "0.50", "0.60"],
    )
    is_favorite: bool | None = Field(
        None,
        description="True if a task is a favorite task. "
                    "Favorite tasks show up in a separate \"Important\" project. "
                    "This value depends on the user making the call to the api.",
    )
    related_tasks: RelatedTaskMap | None = Field(
        None, description="All related tasks, grouped by their relation kind"
    )


class TaskCreate(TaskBase):
    title: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="The task text. This is what you'll see in the project."
    )


class TaskUpdate(TaskBase):
    title: Annotated[str, StringConstraints(min_length=1)] | None = Field(
        None, description="The task text. This is what you'll see in the project."
    )


class Task(TaskBase):
    title: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="The task text. This is what you'll see in the project."
    )
    # read-write
    identifier: str | None = Field(
        None,
        description="The task identifier, based on the project identifier and the task's index",
    )
    is_unread: bool | None = None

    # read-only
    id: int | None = Field(None, description="The unique, numeric id of this task.")
    bucket_id: int | None = Field(
        None,
        description="The bucket id. "
                    "Will only be populated when the task is accessed via a view with buckets."
                    "Can be used to move a task between buckets. "
                    "In that case, the new bucket must be in the same view as the old one.",
    )
    project_id: int | None = Field(
        None, description="The project this task belongs to."
    )
    cover_image_attachment_id: int | None = Field(
        None,
        description="If this task has a cover image, "
                    "the field will return the id of the attachment that is the cover image.",
    )
    attachments: list[TaskAttachment] | None = Field(
        None,
        description="All attachments this task has. "
                    "This property is read-only. "
                    "You must use the separate endpoint to add attachments to a task.",
    )
    labels: list[Label] | None = Field(
        None,
        description="An array of labels which are associated with this task. This property is read-only, "
                    "you must use the separate endpoint to add labels to a task.",
    )
    index: int | None = Field(
        None, description="The task index, calculated per project"
    )
    created: str | None = Field(
        None,
        description="A timestamp when this task was created. "
                    "You cannot change this value.",
    )
    updated: str | None = Field(
        None,
        description="A timestamp when this task was last updated. You cannot change this value.",
    )
    created_by: User | None = Field(
        None, description="The user who initially created the task."
    )
    done_at: str | None = Field(
        None,
        description="The time when a task was marked as done. "
                    "This field is system-controlled and cannot be set via API. ",
    )

    # updates not via update task endpoint
    position: float | None = Field(
        None,
        description="The position of the task - any task project can be sorted as usual by this parameter."
                    "When accessing tasks via views with buckets, "
                    "this is primarily used to sort them based on a range."
                    "Positions are always saved per view. "
                    "They will automatically be set if you request the tasks through a view endpoint, "
                    "otherwise they will always be 0. "
                    "To update them, take a look at the Task Position endpoint.",
    )
    subscription: Subscription | None = Field(
        None,
        description="The subscription status for the user reading this task. "
                    "You can only read this property, use the subscription endpoints to modify it."
                    "Will only returned when retrieving one task.",
    )

    # Parameterized
    buckets: list[Bucket] | None = Field(
        None,
        description="All buckets across all views this task is part of. "
                    "Only present when fetching tasks with the `expand` parameter set to `buckets`.",
    )
    comment_count: int | None = Field(
        None,
        description="Comment count of this task. "
                    "Only present when fetching tasks with the `expand` parameter set to `comment_count`.",
    )
    comments: list[TaskComment] | None = Field(
        None,
        description="All comments of this task. "
                    "Only present when fetching tasks with the `expand` parameter set to `comments`.",
    )
    reactions: ReactionMap | None = Field(
        None,
        description="All Reactions on that task. "
                    "Only present when fetching tasks with the `expand` parameter set to `reactions`.")


class RelatedTaskMap(RootModel[dict[str, list[Task]]]):
    root: dict[str, list[Task]]
