# from src.vikunja_client import list_projects ,get_project ,create_project ,update_project ,delete_project
import json
from pathlib import Path

import httpx
import pendulum
import pytest
import docker
from fastmcp import Client
from fastmcp.client import FastMCPTransport
from inline_snapshot import snapshot
from sqlalchemy.sql.functions import user

from src.client import mcp
from src.models.models import Project, Permission
from rich import print

from src.models.user import User


@pytest.fixture(scope="session")
def start_vikunja_server():
    client = docker.DockerClient.from_env()
    container = client.containers.run(
        "vikunja/vikunja:latest",
        command="web",
        user="0:0",
        volumes={
            f"{Path.cwd().__str__()}/tests/docker/conf.yml": {
                "bind": "/app/vikunja/config.yml",
                "mode": "ro",
            },
            f"{Path.cwd().__str__()}/tests/docker/vikunja.db": {
                "bind": "/db/vikunja.db",
                "mode": "rw",
            },
        },
        ports={"3456": "3456"},
        detach=True,
    )

    for line in container.logs(stream=True):
        if "HTTP server listening on :3456" in line.__str__():
            print("server started")
            break

    yield container
    container.kill()


@pytest.fixture(scope="session")
async def start_httpx_client():
    httpx_client = httpx.AsyncClient(
        base_url="http://127.0.0.1", headers={"Authorization": "Bearer hplHwQ"}
    )
    yield httpx_client
    await httpx_client.aclose()


@pytest.fixture(scope="function")
async def start_mcp_client():
    async with Client(transport=mcp) as mcp_client:
        yield mcp_client
        await mcp_client.close()


@pytest.fixture(scope="function")
async def create_user(httpx_client: httpx.AsyncClient):
    await httpx_client.patch(
        "/test/user",
        json=json.dumps(
            {
                "created": pendulum.now().to_iso8601_string(),
                "email": "test@domen.lie",
                "id": 0,
                "name": "test_name",
                "updated": pendulum.now().to_iso8601_string(),
                "username": "test_username",
            }
        ),
    )


@pytest.fixture
def project():
    # user = User()
    return Project(title="title", description="description", hex_color="#ffffff")


# async def test_list_tools(mcp_client: Client[FastMCPTransport]):
#     tools = await mcp_client.list_tools()
#     assert len(tools) == snapshot(9)


# async def test_list_projects(mcp_client: Client[FastMCPTransport]):
#     result = await mcp_client.call_tool("list_projects", {"page": 2, "per_page": 1})
#     result = result.structured_content
#     assert result == snapshot(
#         {
#             "result": [
#                 {
#                     "id": 3,
#                     "title": "Inbox",
#                     "description": "",
#                     "identifier": "",
#                     "hex_color": "",
#                     "parent_project_id": 0,
#                     "owner": {
#                         "id": 2,
#                         "name": "",
#                         "username": "murek",
#                         "created": "2026-01-27T20:59:00Z",
#                         "updated": "2026-01-27T20:59:00Z",
#                     },
#                     "is_archived": False,
#                     "background_information": None,
#                     "background_blur_hash": "",
#                     "is_favorite": False,
#                     "position": 2576980377.6000004,
#                     "views": [
#                         {
#                             "id": 9,
#                             "title": "List",
#                             "project_id": 3,
#                             "view_kind": "list",
#                             "filter": {
#                                 "s": "",
#                                 "sort_by": None,
#                                 "order_by": None,
#                                 "filter": "done = false",
#                                 "filter_include_nulls": False,
#                             },
#                             "position": 100,
#                             "bucket_configuration_mode": "none",
#                             "bucket_configuration": None,
#                             "default_bucket_id": 0,
#                             "done_bucket_id": 0,
#                             "updated": "2026-01-27T20:59:00Z",
#                             "created": "2026-01-27T20:59:00Z",
#                         },
#                         {
#                             "id": 10,
#                             "title": "Gantt",
#                             "project_id": 3,
#                             "view_kind": "gantt",
#                             "filter": None,
#                             "position": 200,
#                             "bucket_configuration_mode": "none",
#                             "bucket_configuration": None,
#                             "default_bucket_id": 0,
#                             "done_bucket_id": 0,
#                             "updated": "2026-01-27T20:59:00Z",
#                             "created": "2026-01-27T20:59:00Z",
#                         },
#                         {
#                             "id": 11,
#                             "title": "Table",
#                             "project_id": 3,
#                             "view_kind": "table",
#                             "filter": None,
#                             "position": 300,
#                             "bucket_configuration_mode": "none",
#                             "bucket_configuration": None,
#                             "default_bucket_id": 0,
#                             "done_bucket_id": 0,
#                             "updated": "2026-01-27T20:59:00Z",
#                             "created": "2026-01-27T20:59:00Z",
#                         },
#                         {
#                             "id": 12,
#                             "title": "Kanban",
#                             "project_id": 3,
#                             "view_kind": "kanban",
#                             "filter": None,
#                             "position": 400,
#                             "bucket_configuration_mode": "manual",
#                             "bucket_configuration": None,
#                             "default_bucket_id": 7,
#                             "done_bucket_id": 9,
#                             "updated": "2026-01-27T20:59:00Z",
#                             "created": "2026-01-27T20:59:00Z",
#                         },
#                     ],
#                     "max_permission": None,
#                     "created": "2026-01-27T20:59:00Z",
#                     "updated": "2026-01-31T12:38:40Z",
#                 }]
#         }
#     )


async def test_create_project(start_mcp_client: Client[FastMCPTransport], project: Project):
    result = await start_mcp_client.call_tool("create_project", {"project": project})
    result = result.structured_content
    assert result == snapshot(
        {
            "message": "Unmarshal type error: expected=models.Project, got=string, field=, offset=523"
        }
    )


def test_get_project():
    pass


def test_update_project():
    pass


def test_delete_project():
    pass


# TODO: make tests, see what i can't change trou specific
