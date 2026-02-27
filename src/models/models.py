from __future__ import annotations

import random
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from src.utils import generate_random_color


class LabelCreate(BaseModel):
    description: str | None = Field(None, description="The label description.")
    hex_color: Annotated[str, StringConstraints(max_length=7)] = Field(
        default=generate_random_color(),
        description="The hex color of this label."
    )
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] | None = Field(
        None,
        description="The title of the label. "
                    "You'll see this one on tasks associated with it.",
    )


class LabelUpdate(LabelCreate):
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        generate_random_color, description="The color this label has in hex format."
    )


class LabelTask(BaseModel):
    created: str | None = Field(
        None,
        description="A timestamp when this task-label relation was created. You cannot change this value.",
    )
    label_id: int = Field(
        description="The label id you want to associate with a task."
    )


class User(BaseModel):
    created: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description='A timestamp when this task was created. You cannot change this value.',
    )
    email: Annotated[str, StringConstraints(max_length=250)] | None = Field(
        default="", description="The user's email address."
    )
    id: int | None = Field(default=0, description='The unique, numeric id of this user.')
    name: str | None = Field(default="", description='The full name of the user.')
    updated: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description='A timestamp when this task was last updated. You cannot change this value.',
    )
    username: Annotated[str, StringConstraints(max_length=250)] | None = Field(
        default="", description='The username of the user. Is always unique.'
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


class TaskComment(BaseModel):
    author: User | None = None
    comment: str | None = None
    created: str | None = None
    id: int | None = None
    updated: str | None = None


class TaskCommentCreate(BaseModel):
    comment: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="The text content of the task comment."
    )


class TaskCommentUpdate(BaseModel):
    comment: Annotated[str, StringConstraints(min_length=1)] | None = Field(
        None, description="The text content of the task comment."
    )


class ProjectBase(BaseModel):
    description: str | None = Field(default="", description="The description of the project.")
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        default="", description="The hex color of this project, without # symbol."
    )
    parent_project_id: int | None = Field(default=0, description="The parent project id.")


class ProjectCreate(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] = Field(
        description="The title of the project. You'll see this in the overview."
    )
    hex_color: Annotated[str, StringConstraints(max_length=7)] = Field(
        default_factory=generate_random_color,
        description="The hex color of this project, without # symbol."
    )


class ProjectUpdate(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] | None = Field(
        None, description="The title of the project. You'll see this in the overview."
    )


class Project(ProjectBase):
    title: Annotated[str, StringConstraints(min_length=1, max_length=250)] = Field(
        description="The title of the project. You'll see this in the overview."
    )
    created: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="A timestamp when this project was created. You cannot change this value.",
    )
    id: int | None = Field(default=0, description="The unique, numeric id of this project.")
    is_archived: bool | None = Field(default=False, description="Whether a project is archived.")
    is_favorite: bool | None = Field(
        default=False,
        description="True if a project is a favorite. Favorite projects show up in a separate parent project. "
                    "This value depends on the user making the call to the api.",
    )
    max_permission: Literal[0, 1, 2] | None = None
    owner: User | None = Field(
        default=None, description="The user who created this project."
    )
    updated: str | None = Field(
        None,
        description="A timestamp when this project was last updated. You cannot change this value.",
    )


class TaskBase(BaseModel):
    description: str | None = Field(None, description="The task description.")
    done: bool | None = Field(None, description="Whether a task is done or not.")
    priority: Literal[0, 1, 2, 3, 4, 5] | None = Field(
        None,
        description="The task priority. "
                    "It is possible to sort by this later. "
                    "0: Unset, "
                    "1: Low, "
                    "2: Medium, "
                    "3: High, "
                    "4: Urgent, "
                    "5: DO NOW."
    )
    due_date: str | None = Field(None, description="The time when the task is due. in ISO 8601")
    start_date: str | None = Field(None, description="When this task starts. in ISO 8601")
    end_date: str | None = Field(None, description="When this task ends. in ISO 8601")

    repeat_after: int | None = Field(
        None,
        description="An amount in seconds this task repeats itself. "
                    "If this is set, when marking the task as done, "
                    "it will mark itself as \"undone\" and then increase all remindes and the due date by its amount.",
    )
    repeat_mode: Literal[0, 1, 2] | None = Field(
        None,
        description="Can have three possible values which will trigger when the task is marked as done: "
                    "0 = repeats after the amount specified in repeat_after, "
                    "1 = repeats all dates each months (ignoring repeat_after), "
                    "2 = repeats from the current date rather than the last set date.",
    )
    hex_color: Annotated[str, StringConstraints(max_length=7)] | None = Field(
        None, description="The task color in hex"
    )
    is_favorite: bool | None = Field(
        None,
        description="True if a task is a favorite task. "
                    "Favorite tasks show up in a separate \"Important\" project. "
                    "This value depends on the user making the call to the api.",
    )


class TaskCreate(TaskBase):
    title: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="The task text. This is what you'll see in the project."
    )


class TaskUpdate(TaskBase):
    title: Annotated[str, StringConstraints(min_length=1)] | None = Field(
        None, description="The task text. This is what you'll see in the project."
    )


class Task(TaskUpdate):
    # read-only
    id: int | None = Field(None, description="The unique, numeric id of this task.")
    project_id: int | None = Field(
        None, description="The project this task belongs to."
    )
    labels: list[Label] | None = Field(
        None,
        description="An array of labels which are associated with this task. This property is read-only, "
                    "you must use the remove/add_label_to_task endpoint to change labels assigned to a task.",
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

# TODO: add striping # hex_color on model validation
