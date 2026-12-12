"""Recorrido de Proa SIN credenciales ni red: IOL y Telegram simulados en memoria.

Corre el bot de verdad (mismas reglas, mismo perfil, mismos flujos) y muestra lo que vería el usuario
en el chat: el onboarding, cada aviso con sus botones y una operación confirmada.

OJO: los datos son de prueba (la misma cuenta ficticia de tests/test_bot.py), no de una cuenta real,
y los textos son las plantillas: sin API key, Claude no los reescribe. Para verlo con datos reales del
simulador de IOL, ver "Probalo en 5 minutos" en el README.

Uso:  uv run python scripts/demo_offline.py
"""

import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["STATE_PATH"] = str(Path(tempfile.mkdtemp()) / "state.json")  # no toca el estado local
os.environ["PROA_LLM"] = "off"  # plantillas: sin llamadas a Claude
os.environ["PROA_TRADING"] = "simulador"  # "ejecuta" contra el IOL simulado en memoria

import app.benchmarks  # noqa: E402
import app.bot  # noqa: E402
import app.calendar_events  # noqa: E402
import app.iol_mcp  # noqa: E402
from app.snapshot import CalendarItem  # noqa: E402
from tests.test_bot import FakeIOL, FakeTelegram  # noqa: E402

# Nada sale a la red: sin MCP, sin tasas de referencia externas y con una fecha de resultados fija.
app.bot.chat = lambda *a, **k: "(acá respondería Claude, con las tools de lectura del MCP de IOL)"
app.iol_mcp.access_token = lambda: None
app.iol_mcp.authorized = lambda: False
app.benchmarks.fetch = lambda: []
app.calendar_events.portfolio_items = lambda positions: [
    CalendarItem(day=date.today() + timedelta(days=40), kind="resultados", symbol="GOOGL", detail="fecha estimada")]


class Chat(FakeTelegram):
    """Telegram en memoria que además imprime cada mensaje con sus botones."""

    def send(self, chat_id, text, buttons=None):
        print("\n┌─ Proa escribe " + "─" * 60)
        print("\n".join("│ " + line for line in text.splitlines()))
        if buttons:
            print("│\n│ Botones: " + " · ".join(f"[{label}]" for row in buttons for label, _ in row))
        print("└" + "─" * 74)
        return super().send(chat_id, text, buttons)


def title(text: str) -> None:
    print(f"\n\n{'=' * 76}\n{text}\n{'=' * 76}")


def user(text: str) -> None:
    print(f"\n      → el usuario: {text}")


def tap(bot: app.bot.Bot, match: str, label: str) -> None:
    """Toca el botón del último mensaje cuyo callback empieza o termina con `match`."""
    data = next(d for d in bot.tg.last[1] if d.startswith(match) or d.endswith(match))
    user(f"toca [{label}]")
    bot.handle({"callback_query": {"id": "x", "data": data, "message": {"chat": {"id": 7}}}})


def scenario(bot: app.bot.Bot, name: str, panel: str, **kw: str) -> None:
    print(f"\n      ⏩ panel: {panel}")
    status = bot.run_scenario(name, **kw)
    if not status.startswith("Enviado"):
        print(f"\n      (Proa no escribe) {status}")


def main() -> None:
    bot = app.bot.Bot(Chat(), FakeIOL())

    title("1. Onboarding: consentimiento, 4 preguntas y el perfil que Proa calcula")
    user("escribe /start")
    bot.handle({"message": {"text": "/start", "chat": {"id": 7}}})
    tap(bot, "ob:consentimiento:si", "Acepto y empiezo")
    for data, label in [("ob:horizonte:largo", "En más de 3 años"), ("ob:ante_caida_20:espero", "Espero a que se recupere"),
                        ("ob:conocimiento:1", "Lo básico"), ("ob:efectivo:money_market", "Rindiendo y disponible")]:
        tap(bot, data, label)
    tap(bot, "pf:ok", "Sí, soy así")

    title("2. Plata parada: del aviso a la operación, con confirmación")
    scenario(bot, "plata_parada", "Pasan 5 días con la plata quieta")
    aviso = bot.tg.last[1]
    tap(bot, ":simular", "Simular")
    bot.tg.sent.append(("", aviso))  # vuelve al aviso para tocar otro de sus botones
    tap(bot, ":hacer", "Hacerlo")
    tap(bot, "am:", "25%")
    print(f"\n      (órdenes enviadas a IOL hasta acá: {len(bot.iol.placed())}; nada se ejecuta sin confirmar)")
    tap(bot, "ok:", "✅ Confirmar")
    print(f"\n      (órdenes enviadas a IOL: {bot.iol.placed()})")

    title("3. Fecha de calendario: el aguinaldo como motivo para escribir")
    items = {i.kind: app.calendar_events.item_key(i) for i in reversed(bot.upcoming())}
    scenario(bot, "calendario", "Fecha de calendario · aguinaldo", item=items["aguinaldo"])

    title("4. Usuario inactivo: le escribe al que operaba seguido y dejó; al que es así, no")
    print("\n      panel: usuario Tomi ⚡ (vende en cada caída y vuelve a entrar)")
    bot.set_persona("tomi")
    scenario(bot, "inactivo", "Pasa un mes sin operar")
    print("\n      panel: usuario Sofi 💎 (compró una vez y nunca vendió)")
    bot.set_persona("sofi")
    scenario(bot, "inactivo", "Pasa un mes sin operar")

    title("5. La misma caída, dos mensajes distintos y las mismas opciones")
    print("\n      panel: usuario Tomi ⚡")
    bot.set_persona("tomi")
    scenario(bot, "caida", "Caída de GOOGL")
    print("\n      panel: usuario Sofi 💎")
    bot.set_persona("sofi")
    scenario(bot, "caida", "Caída de GOOGL")

    title("6. Suba fuerte: rotar una parte de la ganancia")
    scenario(bot, "suba", "Suba fuerte")

    print("\n\nFin del recorrido. Todo corrió en memoria: sin red, sin credenciales y sin tocar ninguna cuenta.")


if __name__ == "__main__":
    main()
