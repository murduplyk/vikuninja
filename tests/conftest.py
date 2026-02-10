# import asyncio
# import os
# import time
# from pathlib import Path
#
# import docker
# import httpx
# import pytest
# from docker.errors import NotFound
#
# from fastmcp import Client
# from fastmcp.client import FastMCPTransport
# from httpx import Response
# from src.api.projects import vikunja_client as real_vikunja_client
#
# from src.mcp_server import VIKUNJA_URL


# @pytest.fixture(scope="session", autouse=True)
# def vikunja_container():
#     docker_client = dockerconf.DockerClient.from_env()
#
#     container = None
#     try:
#         container = docker_client.containers.get(container_id="vikunja-test")
#         container.remove()
#     except NotFound:
#         docker_dir = str(Path(__file__).parent / "docker_dir")
#         config_path = str(os.path.join(docker_dir, "conf.yml"))
#         db_path = str(os.path.join(docker_dir, "vikunja.db"))
#
#         os.makedirs(docker_dir, exist_ok=True)
#         with open(config_path, "w") as f:
#             f.write("""
#     service:
#       publicurl: http://localhost:3456
#       cors:
#         enable: true
#         alloworigins:
#           - "*"
#     """)
#         container = docker_client.containers.run(
#             "vikunja/vikunja",
#             name="vikunja-test",
#             ports={"3456/tcp": 3456},
#             user=0,
#             volumes=[
#                 {config_path: {"bind": "/app/vikunja/config.yml", "mode": "ro"}},
#                 {db_path: {"bind": "/app/vikunja/vikunja.db", "mode": "rw"}},
#             ],
#             command="web",
#             detach=True,
#         )
#         # subprocess.run(
#         #     [
#         #         "dockerconf",
#         #         "run",
#         #         "-d",
#         #         "--name=vikunja",
#         #         "-p",
#         #         "3456:3456",
#         #         "-v",
#         #         f"{config_path}:/app/vikunja/config.yml:ro",
#         #         "--config-file",
#         #         "/app/vikunja/config.yml",
#         #         "vikunja/vikunja"
#         #     ],
#         #     check=True,
#         #     capture_output=True,
#         # )
#
#         container.exec_run(["/app/vikunja/vikunja",
#                             "user",
#                             "create",
#                             "-p",
#                             "testpassword",
#                             "-u",
#                             "testuser",
#                             "-e",
#                             "test@mail.hehe"
#                             ])
#
#     time.sleep(1)
#     yield container
#     container.remove()

# @pytest.fixture(scope="session")
# async def token():
#     with httpx.Client(base_url=VIKUNJA_URL) as client:
#         r: Response = client.post("/login", json={
#             "username": "testuser",
#             "password": "testpassword",
#             "long_token": False
#         })
#     global VIKUNJA_TOKEN
#     VIKUNJA_TOKEN = token

