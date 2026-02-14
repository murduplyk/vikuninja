import os
from contextlib import contextmanager

from httpx import Client

VIKUNJA_URL = os.getenv("VIKUNJA_URL", "127.0.0.1:3456/api/v1")
VIKUNJA_TOKEN = os.getenv("VIKUNJA_TOKEN", "Bearer <TOKEN>")


@contextmanager
def vikunja_client():
    with Client(base_url=VIKUNJA_URL,
                      headers={"Authorization": f"Bearer {VIKUNJA_TOKEN}"}) as client:
        yield client

# def update_vikunja_entity(
#     base_url: str,
#     entity_id: int,
#     current_model,
#     update_model,
# ) -> dict | HTTPError:
#     updated = current_model.model_copy(update=update_model.model_dump(exclude_unset=True))
#
#     with vikunja_client() as client:
#         r: Response = client.post(
#             f"{base_url}/{entity_id}",
#             json=updated.model_dump()
#         )
#
#     try:
#         r.raise_for_status()
#     except HTTPStatusError as e:
#         return HTTPError(code=r.status_code, message=str(e))
#
#     return r.json()