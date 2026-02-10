import os
from contextlib import contextmanager

from httpx import Client

VIKUNJA_URL = os.getenv("VIKUNJA_URL")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN")


@contextmanager
def vikunja_client():
    with Client(base_url=VIKUNJA_URL,
                      headers={"Authorization": f"Bearer {VIKUNJA_TOKEN}"}) as client:
        yield client
