from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    StringConstraints,
    field_serializer,
    ValidationError,
    SerializerFunctionWrapHandler,
    ValidatorFunctionWrapHandler,
    field_validator
)


class BaseAuth(BaseModel):
    username: str = Field(
        StringConstraints(max_length=250),
        description="The username of the user, username can't contain \".\""
    )
    password: str = Field(
        StringConstraints(min_length=8, max_length=72),
        description="The password of the user"
    )

    @field_validator("username", mode="after")
    @classmethod
    def is_not_link(cls, text: str, handler: ValidatorFunctionWrapHandler) -> str:
        if "." in text:
            raise ValidationError("username can't contain \".\"")
        return handler(text)


class UserLogin(BaseAuth):
    long_token: bool = True


class UserRegister(BaseAuth):
    email: EmailStr = Field(description="The email address of the user")
    language: str = Field(
        "en",
        description="The language of the user in. "
                    "Must be a valid IETF BCP 47 language code"
    )


class User(BaseModel):
    id: int | None = Field(default=0, description='The unique, numeric id of this user.')
    email: EmailStr | None = Field(
        default=None, description="The user's email address."
    )
    username: Annotated[str, StringConstraints(max_length=250)] | None = Field(
        default="", description='The username of the user. Is always unique.'
    )
    created: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description='A timestamp when this task was created. You cannot change this value.',
    )
    updated: str | None = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description='A timestamp when this task was last updated. You cannot change this value.',
    )


PermissionMap = dict[str, list[str]]
PermissionType = Literal[
    "filters",
    "labels",
    "migration",
    "notifications",
    "other",
    "projects",
    "projects_shares",
    "projects_teams",
    "projects_users",
    "projects_views",
    "projects_views_tasks",
    "projects_webhooks",
    "reactions",
    "tasks",
    "tasks_assignees",
    "tasks_attachments",
    "tasks_comments",
    "tasks_labels",
    "tasks_relations",
    "teams",
    "teams_members",
    "webhooks",
    "all"
]
EXPANDED_PERMISSIONS: PermissionMap = {
    "filters": [
        "create",
        "delete",
        "read_one",
        "update"
    ],
    "labels": [
        "create",
        "delete",
        "read_all",
        "read_one",
        "update"
    ],
    "migration": [
        "ticktick_migrate",
        "ticktick_status",
        "vikunja-file_migrate",
        "vikunja-file_status"
    ],
    "notifications": [
        "read_all",
        "update"
    ],
    "other": [
        "avatar",
        "routes",
        "user",
        "users"
    ],
    "projects": [
        "background",
        "background_delete",
        "backgrounds_upload",
        "create",
        "delete",
        "duplicate",
        "projectusers",
        "read_all",
        "read_one",
        "update",
        "views_buckets",
        "views_buckets_delete",
        "views_buckets_post",
        "views_buckets_put",
        "views_buckets_tasks"
    ],
    "projects_shares": [
        "create",
        "delete",
        "read_all",
        "read_one"
    ],
    "projects_teams": [
        "create",
        "delete",
        "read_all",
        "update"
    ],
    "projects_users": [
        "create",
        "delete",
        "read_all",
        "update"
    ],
    "projects_views": [
        "create",
        "delete",
        "read_all",
        "read_one",
        "update"
    ],
    "projects_views_tasks": [
        "read_all"
    ],
    "projects_webhooks": [
        "create",
        "delete",
        "read_all",
        "update"
    ],
    "reactions": [
        "create",
        "delete",
        "read_all"
    ],
    "tasks": [
        "assignees_bulk",
        "bulk",
        "create",
        "delete",
        "labels_bulk",
        "position",
        "read",
        "read_all",
        "read_one",
        "update"
    ],
    "tasks_assignees": [
        "create",
        "delete",
        "read_all"
    ],
    "tasks_attachments": [
        "create",
        "delete",
        "read_all",
        "read_one"
    ],
    "tasks_comments": [
        "create",
        "delete",
        "read_all",
        "read_one",
        "update"
    ],
    "tasks_labels": [
        "create",
        "delete",
        "read_all"
    ],
    "tasks_relations": [
        "create",
        "delete"
    ],
    "teams": [
        "create",
        "delete",
        "members_admin",
        "read_all",
        "read_one",
        "update"
    ],
    "teams_members": [
        "create",
        "delete"
    ],
    "webhooks": [
        "events"
    ]
}

class Token(BaseModel):
    token: str | None = Field()

class ApiToken(Token):
    id: int | None = Field(description="Token ID")
    title: str = Field(description="Token title")
    permissions: PermissionMap = Field(
        default={},
    )
    created: datetime | None = Field(None)
    expires_at: datetime = Field()


class ApiTokenCreate(BaseModel):
    title: str = Field()
    permissions: list[PermissionType] | PermissionMap = Field()
    expires_at: datetime | None = Field(None)

    @field_serializer("permissions", mode="wrap", when_used="json", return_type=PermissionMap)
    def _translate_permissions(self, permissions, handler: SerializerFunctionWrapHandler) -> PermissionMap:
        if not isinstance(permissions, list):
            raise ValidationError("permissions must be a list")

        if "all" in self.permissions:
            return handler(EXPANDED_PERMISSIONS.copy())

        try:
            translated_permissions = {permission: EXPANDED_PERMISSIONS[permission].copy()
                                      for permission in permissions}
            return handler(translated_permissions)
        except KeyError:
            raise ValidationError("permissions must be a PermissionType")
