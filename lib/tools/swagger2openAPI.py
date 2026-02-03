import json
import sys

import httpx

client = httpx.Client(headers={"content-type": "application/json"}, base_url="https://converter.swagger.io/api/")

def convert_swagger(json_file: str) -> dict:
    open_api = None
    with open(json_file, "rb") as f:
        open_api = client.post("/convert",
                                files={"file": f})
    return open_api.json()

def save_file(file, path):
    with open(path, "wb") as f:
        f.write(json.dumps(file).encode("utf-8"))

if __name__ == '__main__':
    file = convert_swagger(sys.argv[1])
    save_file(file, sys.argv[2])

#TODO: don't work, try to find issue