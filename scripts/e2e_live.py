"""Prueba de punta a punta contra servicios REALES: simulador de IOL (REST), Claude y el MCP de IOL.

Recorre los flujos como un usuario, tocando los mismos botones. Los mensajes de Telegram se capturan
en memoria (no usa el bot real, así no interfiere con un deploy en marcha).

OJO: ejecuta operaciones en el SIMULADOR: una caución, un stop loss (que después borra) y una
rotación chica (vende 10% de GOOGL y compra el destino). No corre contra dinero real.

Uso:  PROA_TRADING=simulador uv run python scripts/e2e_live.py              (completo: opera en el simulador)
      PROA_TRADING=simulador uv run python scripts/e2e_live.py --sin-operar (todo menos confirmar operaciones)
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()
os.environ["STATE_PATH"] = str(Path(tempfile.mkdtemp()) / "state.json")  # no toca el estado real
os.environ["PROA_LOOPS"] = "off"

from app import actions, iol_mcp  # noqa: E402
from app.bot import Bot  # noqa: E402
from app.iol_rest import IOLRest  # noqa: E402


class Capture:
    """Telegram de mentira: guarda lo que Proa mandaría."""

    def __init__(self):
        self.sent = []

    def send(self, chat_id, text, buttons=None):
        self.sent.append((text, [d for row in (buttons or []) for _, d in row]))
        return len(self.sent)

    def answer(self, *a, **k): ...
    def typing(self, *a, **k): ...

    @property
    def text(self):
        return self.sent[-1][0]

    @property
    def buttons(self):
        return self.sent[-1][1]


OPERAR = "--sin-operar" not in sys.argv
MCP = iol_mcp.authorized()  # en una máquina sin la autorización del MCP, esas verificaciones se saltean
if not MCP:
    print("ℹ️  El MCP de IOL no está autorizado en esta máquina: se saltean el stop loss real y el chat con tools.")
results = []
iol = IOLRest()
bot = Bot(Capture(), iol)
tg = bot.tg


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"{'✅' if ok else '❌'} {name}" + (f"  · {detail}" if detail else ""))


def tap(data):
    bot.handle({"callback_query": {"id": "x", "data": data, "message": {"chat": {"id": 1}}}})


def tap_suffix(suffix):
    tap(next(d for d in tg.buttons if d.endswith(suffix)))


def tap_prefix(prefix, index=0):
    tap([d for d in tg.buttons if d.startswith(prefix)][index])


def say(text):
    bot.handle({"message": {"text": text, "chat": {"id": 1}}})


def operations():
    return iol.get("/broker/accounts/activities/operations", start_date="2026-12-01", end_date="2026-12-31",
                   country="all", currency="all", state="all") or []


def show(title):
    print(f"\n----- {title} -----\n{tg.text}\n      botones: {[d.split(':')[-1] for d in tg.buttons]}\n")


if not actions.trading_enabled():
    sys.exit("Falta PROA_TRADING=simulador")
t_start = time.time()

# 1. Onboarding y perfil sobre la cuenta real
say("/start")
check("/start muestra el aviso legal y pide consentimiento", "No es asesoramiento ni una recomendación" in tg.text and "terceros" in tg.text)
tap("ob:consentimiento:si")
check("al aceptar arranca el onboarding", "(1/4)" in tg.text)
for answer in ("ob:horizonte:largo", "ob:ante_caida_20:espero", "ob:conocimiento:1", "ob:efectivo:money_market"):
    tap(answer)
check("el onboarding termina en el perfil", "Para mí sos" in tg.text, bot.state.profile.archetype)
tap("pf:ok")
check("el perfil se muestra de 0 a 100", "de 0 a 100" in tg.text)

# 2. Plata parada: aviso → explicar → simular → hacer → confirmar (caución real)
status = bot.run_scenario("plata_parada")
aviso = bot.state.log[-1]
check("plata parada: llega el aviso con datos reales", status.startswith("Enviado") and "$" in tg.text, status)
check("plata parada: el texto de Claude pasó la validación", aviso.get("llm") is True, "si es False salió la plantilla")
show("AVISO PLATA PARADA")
event_buttons = list(tg.buttons)
tap_suffix(":explicar")
check("explicame más: Claude responde", "Info educativa" in tg.text and len(tg.text) > 80)
print("ℹ️  explicame más usó el MCP:", "Consulté en IOL (MCP)" in tg.text, "(opcional: depende de si le hacen falta datos)")
show("EXPLICAME MÁS")
tap(next(d for d in event_buttons if d.endswith(":simular")))
check("simular: costos reales sin operar", "Simulación" in tg.text and "Todavía no operé nada" in tg.text)
show("SIMULAR")
before = len(operations())
tap(next(d for d in event_buttons if d.endswith(":hacer")))
tap_prefix("am:")  # 25%
check("hacer: pide confirmación antes de operar", "Revisá antes de confirmar" in tg.text and len(operations()) == before)
show("CONFIRMACIÓN CAUCIÓN")
if OPERAR:
    tap_prefix("ok:")
    time.sleep(2)
    ops = operations()
    check("confirmar: la caución se ejecutó en el simulador", "✅" in tg.text and len(ops) == before + 1
          and "auci" in ops[0].get("type", ""), f"{ops[0].get('type')} {ops[0].get('executed', {}).get('amount')} {ops[0].get('status')}")
else:
    tap_prefix("ko:")
    check("cancelar: no se operó", "No operé nada" in tg.text and len(operations()) == before)

# 3. Tomi: caída real → proteger → stop loss real por MCP (y limpieza)
check("persona Tomi: trader inquieto", "Trader inquieto" in (bot.set_persona("tomi") and tg.text))
status = bot.run_scenario("caida")
tomi = {d.split(":")[2] for d in tg.buttons}
check("Tomi: llega el antipánico", status.startswith("Enviado"), status)
show("ANTIPÁNICO TOMI")
tap_suffix(":proteger")
tap_prefix("fl:", 1)  # 10% abajo
if not MCP:
    check("proteger: sin MCP, Proa vigila el piso", "GOOGL" in bot.state.floors)
    bot.state.floors.clear()
else:
    check("proteger: ofrece un stop loss real", "Stop loss en GOOGL" in tg.text)
if not MCP:
    pass
elif OPERAR:
    tap_prefix("ok:")
    listing = iol_mcp.call_tool("get_stop_loss_and_take_profit")
    stops = [s for s in json.loads(listing or "[]") if s.get("asset") == "GOOGL" and s.get("type") == "stop_loss"]
    check("proteger: el stop loss existe en IOL (MCP)", "✅" in tg.text and len(stops) >= 1, f"{stops[:1]}")
    for s in stops:
        iol_mcp.call_tool("delete_stop_loss_or_take_profit", {"alert_id": int(s["id"]), "rationale": "limpieza de prueba e2e"})
    left = [s for s in json.loads(iol_mcp.call_tool("get_stop_loss_and_take_profit") or "[]") if s.get("asset") == "GOOGL"]
    check("limpieza: el stop loss de prueba quedó borrado", not left)
else:
    tap_prefix("ko:")

# 4. Sofi: misma caída, otras opciones; suba → rotación real
check("persona Sofi: holder de acero", "Holder de acero" in (bot.set_persona("sofi") and tg.text))
bot.run_scenario("caida")
sofi = {d.split(":")[2] for d in tg.buttons}
check("la misma caída ofrece las mismas opciones a los dos (cambia el mensaje, no la oferta)", tomi == sofi,
      f"{sorted(sofi - {'explicar', 'ahora_no'})}")
show("ANTIPÁNICO SOFI")
status = bot.run_scenario("suba")
check("Sofi: llega el anti-euforia", status.startswith("Enviado"), status)
show("ANTI-EUFORIA SOFI")
tap_suffix(":rotar")
dest = tg.buttons[0].split(":")[2]
tap(tg.buttons[0])
tap_prefix("am:")  # 10%
check("rotar: muestra el resumen con comisiones", "Rotación" in tg.text and dest in tg.text)
show("CONFIRMACIÓN ROTACIÓN")
if OPERAR:
    before = len(operations())
    tap_prefix("ok:")
    time.sleep(3)
    ops = operations()
    new = ops[: len(ops) - before]
    kinds = sorted((o.get("type"), o.get("symbol"), o.get("status")) for o in new)
    check("rotar: se ejecutaron la venta y la compra", "✅" in tg.text and len(new) == 2, f"{kinds}")
else:
    tap_prefix("ko:")

# 5. Chat libre con el MCP
say("¿Cuánto paga hoy la caución a 7 días?")
if MCP:
    check("chat libre: responde consultando el MCP de IOL", "Consulté en IOL (MCP)" in tg.text)
else:
    check("chat libre: responde (sin MCP en esta máquina)", "Info educativa" in tg.text)
show("CHAT LIBRE")

# 5b. Calendario: aguinaldo (fecha real) y resultados de GOOGL (viajando a la fecha)
from app import calendar_events  # noqa: E402

bot.set_persona(None)
upcoming = bot.upcoming()
print("próximas fechas:", [(i.day.isoformat(), i.kind, i.symbol) for i in upcoming[:8]])
for kind in ("aguinaldo", "resultados"):
    item = next((i for i in upcoming if i.kind == kind), None)
    if item is None:
        check(f"calendario: hay una fecha de {kind}", False, "la fuente no devolvió nada")
        continue
    status = bot.run_scenario("calendario", item=calendar_events.item_key(item))
    check(f"calendario: llega el aviso de {kind}", status.startswith("Enviado") and bot.state.log[-1].get("llm") is True, status)
    show(f"CALENDARIO {kind.upper()}")

# 6. Ahora no → silencia
bot.set_persona(None)
bot.run_scenario("plata_parada")
tap_suffix(":ahora_no")
tap_prefix("no:", 2)  # "Avisame más tarde"
check("ahora no: el aviso queda silenciado", "plata_parada:ARS" in bot.state.snoozed)

# 7. Loop proactivo sobre la cuenta real
try:
    sent = bot.tick()
    check("loop proactivo: revisa la cuenta real sin errores", True, f"{sent} aviso(s)")
except Exception as e:  # noqa: BLE001
    check("loop proactivo: revisa la cuenta real sin errores", False, repr(e)[:200])

# 8. Panel de operador (sin los loops del bot, para no interferir con un deploy)
from fastapi.testclient import TestClient  # noqa: E402

import app.web as web  # noqa: E402

with TestClient(web.app) as client:
    check("panel: /health responde", client.get("/health").json().get("status") == "ok")
    web.bot.tg, web.bot.state.chat_id = Capture(), 1
    page = client.get("/")
    check("panel: carga con perfil, personas y caídas reales", page.status_code == 200 and "Sofi" in page.text
          and "bajó" in page.text and "Perfil" in page.text)
    page = client.post("/scenario", data={"name": "plata_parada"})
    check("panel: disparar un escenario manda el aviso", "Enviado" in page.text and len(web.bot.tg.sent) == 1)
    kinds = {e["kind"] for e in client.get("/api/state?after=0").json()["feed"]}
    check("panel: la actividad en vivo muestra API, regla, Claude y Telegram", {"api", "regla", "claude", "telegram"} <= kinds, sorted(kinds))

failed = [name for name, ok in results if not ok]
print(f"\n===== {len(results) - len(failed)}/{len(results)} verificaciones OK en {time.time() - t_start:.0f}s =====")
for name in failed:
    print("FALLÓ:", name)
sys.exit(1 if failed else 0)
