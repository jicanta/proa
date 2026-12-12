"""Crea el volumen /data del servicio en Railway por su API (la CLI falla con tokens de proyecto).

Uso:  uv run python scripts/railway_volume.py
Lee RAILWAY_TOKEN (token de proyecto) del entorno. No muestra el token.
"""

import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ.get("RAILWAY_TOKEN")
if not TOKEN:
    sys.exit("Falta RAILWAY_TOKEN")
SERVICE = os.environ.get("RAILWAY_SERVICE", "proa")
MOUNT = "/data"
API = "https://backboard.railway.com/graphql/v2"


def gql(query: str, variables: dict | None = None) -> dict:
    r = httpx.post(API, json={"query": query, "variables": variables or {}},
                   headers={"Project-Access-Token": TOKEN}, timeout=30)
    data = r.json()
    if data.get("errors"):
        sys.exit("Railway respondió con error: " + "; ".join(e.get("message", "?") for e in data["errors"]))
    return data["data"]


scope = gql("query { projectToken { projectId environmentId } }")["projectToken"]
project = gql("""query($id: String!) { project(id: $id) {
  name
  services { edges { node { id name } } }
  volumes { edges { node { id name volumeInstances { edges { node { mountPath serviceId } } } } } }
} }""", {"id": scope["projectId"]})["project"]
services = {e["node"]["name"]: e["node"]["id"] for e in project["services"]["edges"]}
print(f"proyecto: {project['name']} · servicios: {sorted(services)}")
if SERVICE not in services:
    sys.exit(f"No existe el servicio {SERVICE!r}")

for edge in project["volumes"]["edges"]:
    for inst in edge["node"]["volumeInstances"]["edges"]:
        if inst["node"]["serviceId"] == services[SERVICE] and inst["node"]["mountPath"] == MOUNT:
            print(f"El volumen {MOUNT} ya existe ({edge['node']['name']}).")
            sys.exit(0)

created = gql("""mutation($input: VolumeCreateInput!) { volumeCreate(input: $input) { id name } }""",
              {"input": {"projectId": scope["projectId"], "environmentId": scope["environmentId"],
                         "serviceId": services[SERVICE], "mountPath": MOUNT}})["volumeCreate"]
print(f"✅ Volumen creado: {created['name']} montado en {MOUNT}")
