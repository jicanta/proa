"""Prueba el DEPLOY de punta a punta por su panel: dispara cada escenario y verifica en la traza
que se cumplió cada etapa (API de IOL, regla, Claude validado, Telegram).

OJO: manda mensajes reales al chat conectado. Al terminar deja la demo reiniciada.
Uso:  uv run python scripts/deploy_smoke.py     (necesita RAILWAY_TOKEN en el entorno, o PANEL_PASSWORD)
"""

import json
import os
import re
import subprocess
import sys
import time

import httpx
from dotenv import load_dotenv

load_dotenv()
URL = os.environ.get("PROA_URL", "https://proa-production-62377e06.up.railway.app")
password = os.environ.get("PANEL_PASSWORD")
if not password:  # se lee del deploy y se usa sin mostrarla
    out = subprocess.run(["railway", "variables", "--service", os.environ.get("RAILWAY_SERVICE", "proa"), "--json"],
                         capture_output=True, text=True, check=True).stdout
    password = json.loads(out).get("PANEL_PASSWORD", "")
c = httpx.Client(base_url=URL, auth=("proa", password), timeout=120)
results, last = [], 0


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"{'✅' if ok else '❌'} {name}" + (f"  · {detail}" if detail else ""))


def feed():
    global last
    new = c.get(f"/api/state?after={last}").json()["feed"]
    if new:
        last = new[-1]["id"]
    return new


def run(label, path, data, expect, stages=()):
    feed()
    t0 = time.time()
    message = c.post(path, data=data).json().get("message", "")
    took = time.time() - t0
    entries = feed()
    kinds = {e["kind"] for e in entries}
    rejected = [e["detail"] for e in entries if e["kind"] == "claude" and "RECHAZADO" in e["title"]]
    ok = expect in message and set(stages) <= kinds
    check(label, ok, f"{took:.1f}s · {message[:70]} · etapas: {sorted(kinds)}" + (f" · validador rechazó: {rejected}" if rejected else ""))


health = c.get("/health").json()
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
check("el deploy corre el último commit", health["version"] == head, f"deploy {health['version']} · repo {head}")
ch = health["checks"]
check("autochequeo del deploy", ch.get("iol_api") and ch.get("iol_mcp_tools", 0) > 0 and ch.get("claude_key")
      and ch.get("ejecucion_en_simulador") and ch.get("estado_persistente"), str(ch))
if not health["estado"]["chat_conectado"]:
    sys.exit("Falta darle /start al bot: sin chat conectado no se pueden probar los avisos.")
page = c.get("/")
check("el panel carga", page.status_code == 200 and "Actividad en vivo" in page.text)
aguinaldo = re.search(r'value="(aguinaldo:[^"]*)"', page.text)

run("reiniciar la demo", "/reset", {}, "reiniciada")
run("cuenta real: perfil", "/persona", {"persona": "real"}, "cuenta real", ("telegram",))
# La cuenta ya se leyó al cargar el panel (queda 60 s en memoria), así que acá no se exige otra llamada a la API.
run("plata parada (cuenta real)", "/scenario", {"name": "plata_parada"}, "Enviado", ("regla", "claude", "telegram"))
run("Tomi: ya te conozco", "/persona", {"persona": "tomi"}, "Tomi", ("telegram",))
run("Tomi: caída del 25/09/2025 → le avisa", "/scenario", {"name": "caida", "day": "2025-09-25"}, "Enviado", ("regla", "claude", "telegram"))
run("Tomi: un mes sin operar → le avisa", "/scenario", {"name": "inactivo"}, "Enviado", ("regla", "claude", "telegram"))
run("Sofi: ya te conozco", "/persona", {"persona": "sofi"}, "Sofi", ("telegram",))
run("Sofi: un mes sin operar → no es un bache", "/scenario", {"name": "inactivo"}, "no es un bache", ("regla",))
run("Sofi: misma caída → aviso distinto (dato del precio)", "/scenario", {"name": "caida", "day": "2025-09-25"}, "Enviado", ("regla", "claude", "telegram"))
run("Sofi: suba fuerte", "/scenario", {"name": "suba"}, "Enviado", ("regla", "claude", "telegram"))
run("cuenta real de nuevo", "/persona", {"persona": "real"}, "cuenta real", ("telegram",))
if aguinaldo:
    run("calendario: aguinaldo", "/scenario", {"name": "calendario", "item": aguinaldo.group(1)}, "Enviado", ("regla", "claude", "telegram"))
else:
    check("calendario: hay una fecha de aguinaldo en el panel", False)
run("dejar la demo reiniciada", "/reset", {}, "reiniciada")

failed = [n for n, ok in results if not ok]
print(f"\n===== DEPLOY: {len(results) - len(failed)}/{len(results)} verificaciones OK =====")
for n in failed:
    print("FALLÓ:", n)
sys.exit(1 if failed else 0)
