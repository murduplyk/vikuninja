import asyncio
import os
import subprocess
import time
from pathlib import Path

import docker
import pytest
from docker.errors import NotFound
import shutil
from fastmcp import Client
from fastmcp.client import FastMCPTransport
from httpx import Response

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
CONTAINER_DIR = Path(__file__).parent / "container_data"

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    shutil.copyfile(Path(CONTAINER_DIR / "vikunja.db.b"), Path(CONTAINER_DIR / "vikunja.db"))

@pytest.fixture(scope="session", autouse=True)
def vikunja_container():
    docker_client = docker.DockerClient.from_env()

    container = None
    try:
        container = docker_client.containers.get(container_id="vikunja-test")
        container.start()
    except NotFound:
        os.makedirs(CONTAINER_DIR, exist_ok=True)
        with open(CONTAINER_DIR / "conf.yml", "w") as f:
            f.write("""
service:
  publicurl: http://localhost:3456
  cors:
    enable: true
    alloworigins:
      - "*"
""")
        subprocess.run(
            [
                "docker",
                "run",
                "-d",
                "--name=vikunja-test",
                "-p",
                "3456:3456",
                "-u",
                "0:0",
                "-v",
                f"{CONTAINER_DIR}/conf.yml:/etc/vikunja/config.yml/:ro",
                "-v",
                f"{CONTAINER_DIR}:/db/:rw",
                "vikunja/vikunja",
                "web"
            ]
        )
    time.sleep(2)
    yield container
    container.stop()
