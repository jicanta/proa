"""Panel de operador y vista de impacto. Levanta también el bot (long polling) y el loop proactivo.

Correr:  PROA_TRADING=simulador uv run uvicorn app.web:app --port 8000
"""

from __future__ import annotations

import html
import logging
import os
import secrets
import threading
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

from app import actions, calendar_events, fmt, iol_mcp, personas  # noqa: E402
from app.bot import Bot  # noqa: E402
from app.channels.telegram import Telegram, TelegramError  # noqa: E402
from app.iol_rest import IOLError, IOLRest  # noqa: E402
from app.writer import CONCEPTS  # noqa: E402

log = logging.getLogger("proa.web")
bot: Bot | None = None
flash = ""  # último resultado, para mostrarlo en el panel
checks: dict[str, object] = {}  # autochequeo al arrancar; se informa en /health (sin secretos)
STARTED = datetime.now(timezone.utc).isoformat(timespec="seconds")  # cuándo arrancó este proceso


def self_check(b: Bot) -> None:
    """Prueba cada dependencia una vez al arrancar: IOL, MCP de IOL, Telegram y la key de Claude."""
    try:
        b.iol.token()
        checks["iol_api"] = True
    except IOLError:
        checks["iol_api"] = False
    try:
        checks["iol_mcp_tools"] = len(iol_mcp.list_tools()) if iol_mcp.authorized() else 0
    except Exception as e:  # noqa: BLE001  (el MCP es opcional: no puede frenar el arranque)
        log.warning("Autochequeo del MCP: %s", type(e).__name__)
        checks["iol_mcp_tools"] = -1
    checks["telegram_bot"] = b.username or None
    checks["claude_key"] = bool(os.environ.get("ANTHROPIC_API_KEY"))
    checks["ejecucion_en_simulador"] = actions.trading_enabled()
    checks["estado_persistente"] = os.path.ismount(os.path.dirname(os.environ.get("STATE_PATH", "")) or "/nonexistent")
    log.info("Autochequeo: %s", checks)


@asynccontextmanager
async def lifespan(_: FastAPI):
    global bot
    bot = Bot(Telegram(os.environ["TELEGRAM_BOT_TOKEN"]), IOLRest())
    try:
        bot.username = bot.tg.me().get("username", "")
    except TelegramError as e:
        log.error("Telegram no responde: %s", e)
    threading.Thread(target=self_check, args=(bot,), daemon=True).start()
    if os.environ.get("PROA_LOOPS", "on") != "off":  # "off": solo el panel (pruebas, o si otro proceso ya atiende el bot)
        threading.Thread(target=bot.poll_forever, daemon=True).start()
        threading.Thread(target=bot.tick_forever, daemon=True).start()
    log.info("Proa arriba. Bot: @%s · ejecución en simulador: %s", bot.username, actions.trading_enabled())
    yield


app = FastAPI(title="Proa", lifespan=lifespan)
security = HTTPBasic(auto_error=False)


def guard(credentials: Annotated[HTTPBasicCredentials | None, Depends(security)]) -> None:
    """Si hay PANEL_PASSWORD, el panel pide usuario 'proa' y esa contraseña."""
    password = os.environ.get("PANEL_PASSWORD")
    if not password:
        return
    ok = credentials is not None and secrets.compare_digest(credentials.password, password)
    if not ok:
        raise HTTPException(401, "Panel protegido", headers={"WWW-Authenticate": "Basic"})


def the_bot() -> Bot:
    if bot is None:
        raise HTTPException(503, "Proa está arrancando")
    return bot


def b_done(answers: dict) -> bool:
    return all(k in answers for k in ("horizonte", "ante_caida_20", "conocimiento", "efectivo"))


def _bar(label: str, value: float) -> str:
    """Todas las dimensiones se muestran de 0 a 100."""
    width = max(0, min(100, value))
    return (f'<div class="dim"><span>{label}</span><div class="track"><div class="fill" style="width:{width:.0f}%"></div></div>'
            f"<b>{value:.0f}</b></div>")


STYLE = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#16181d;--mute:#5b6270;--line:#e3e6eb;--accent:#0a7d5a;--warn:#b45309}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#101216;--card:#191c22;--ink:#eceef2;--mute:#9aa2af;--line:#2a2f38;--accent:#35c597;--warn:#f0a851}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:20px 16px 60px}h1{font-size:22px;margin:0}h2{font-size:15px;margin:0 0 10px;color:var(--mute);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:16px}.top span{color:var(--mute)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.flash{border-color:var(--accent);margin-bottom:14px}.warn{border-color:var(--warn);margin-bottom:14px}
form{display:inline}button{font:inherit;padding:9px 14px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;margin:0 6px 8px 0}
button.go{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}button.on{outline:2px solid var(--accent)}
select{font:inherit;padding:8px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--ink);margin:0 6px 8px 0;max-width:100%}
.dim{display:grid;grid-template-columns:110px 1fr 40px;gap:10px;align-items:center;margin:6px 0}.dim span{color:var(--mute)}
.track{height:8px;background:var(--line);border-radius:9px;overflow:hidden}.fill{height:100%;background:var(--accent)}
.big{font-size:26px;font-weight:700}.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.kpis small{color:var(--mute);display:block}
table{width:100%;border-collapse:collapse;font-size:13px}td{padding:6px 8px;border-top:1px solid var(--line);vertical-align:top}td:first-child{white-space:nowrap;color:var(--mute)}
.wrap{overflow-x:auto}p{margin:6px 0}.mute{color:var(--mute)}
"""


@app.get("/", response_class=HTMLResponse, dependencies=[Depends(guard)])
def panel() -> str:
    global flash
    b = the_bot()
    st, p = b.state, b.state.profile
    message, flash = flash, ""
    try:
        bars = b.real_snapshot().price_history.get(personas.SYMBOL, [])
        drops = personas.replay_candidates(bars)
    except IOLError as e:
        drops, message = [], f"IOL no responde: {e}"

    def persona_button(pid: str, label: str) -> str:
        active = (st.persona or "real") == pid
        return (f'<form method="post" action="/persona"><input type="hidden" name="persona" value="{pid}">'
                f'<button class="{"on" if active else ""}">{html.escape(label)}</button></form>')

    people = persona_button("real", "Cuenta real del simulador") + "".join(
        persona_button(pid, per.name) for pid, per in personas.PERSONAS.items())
    blurb = personas.PERSONAS[st.persona].blurb if st.persona else "Saldo, posiciones y movimientos reales de la cuenta del equipo."
    options = "".join(f'<option value="{e.bottom.isoformat()}">{fmt.day(e.bottom)} · bajó {fmt.pct(abs(e.drop))}</option>' for e in drops)
    try:
        dates = b.upcoming()[:10]
    except IOLError:
        dates = []
    names = {"aguinaldo": "aguinaldo", "trimestre": "cierre de trimestre", "elecciones": "elecciones",
             "resultados": "resultados de", "cobro": "cobro de"}
    date_options = "".join(
        f'<option value="{html.escape(calendar_events.item_key(i))}">{fmt.day(i.day)} · {names.get(i.kind, i.kind)}'
        f'{" " + html.escape(i.symbol) if i.symbol else ""}</option>' for i in dates)
    log_rows = "".join(
        f"<tr><td>{html.escape(str(entry.get('at', ''))[11:])}</td><td><b>{html.escape(str(entry.get('what', '')))}</b></td>"
        f"<td>{html.escape(', '.join(f'{k}={v}' for k, v in entry.items() if k not in ('at', 'what', 'facts'))[:160])}</td></tr>"
        for entry in reversed(st.log[-14:]))
    connected = (f"Conectado a un chat de Telegram." if st.chat_id else
                 f"Nadie le dio /start todavía. Abrí t.me/{html.escape(b.username)} y mandale /start.")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Proa · panel</title><style>{STYLE}</style></head><body><main>
<div class="top"><h1>⛵ Proa · panel de operador</h1><span>@{html.escape(b.username)} · {connected}</span></div>
{f'<div class="card flash">{html.escape(message)}</div>' if message else ''}
{'' if actions.trading_enabled() else '<div class="card warn">Ejecución deshabilitada: falta PROA_TRADING=simulador. Los avisos y simulaciones funcionan; confirmar una operación va a fallar.</div>'}
<div class="grid">
<div class="card"><h2>1 · Quién es el usuario</h2>{people}<p class="mute">{html.escape(blurb)}</p>
<p class="mute">Al elegir, Proa recalcula el perfil y manda el “ya te conozco”.</p></div>
<div class="card"><h2>2 · Qué pasa en el mercado</h2>
<form method="post" action="/scenario"><input type="hidden" name="name" value="plata_parada"><button class="go">⏩ Pasan 5 días con la plata quieta</button></form>
<form method="post" action="/scenario"><input type="hidden" name="name" value="caida"><select name="day">{options}</select><button class="go">⏩ Caída real de {personas.SYMBOL}</button></form>
<form method="post" action="/scenario"><input type="hidden" name="name" value="suba"><button class="go">⏩ Suba fuerte</button></form>
<form method="post" action="/scenario"><input type="hidden" name="name" value="calendario"><select name="item">{date_options}</select><button class="go">⏩ Fecha de calendario</button></form>
<form method="post" action="/tick"><button>Revisar la cuenta ahora</button></form>
<p class="mute">Las caídas son reales: salen del historial de precios de IOL. Las fechas son las del calendario real: aguinaldo, trimestre, elecciones, resultados (Nasdaq) y cobros (MCP de IOL).</p></div>
<div class="card"><h2>Perfil · {html.escape(p.archetype)}</h2>
{_bar("riesgo", p.riesgo)}{_bar("temperamento", p.temperamento)}{_bar("conocimiento", p.conocimiento / 3 * 100)}{_bar("liquidez", p.liquidez)}{_bar("rotación", p.rotacion)}
<p class="mute">Todo de 0 a 100. Temperamento: 0 = nervioso, 100 = aguanta todo. Cambia con cada respuesta.</p></div>
<div class="card"><h2>Impacto</h2><div class="kpis">
<div><span class="big">{len(st.concepts_seen)}</span><small>de {len(CONCEPTS)} conceptos aprendidos</small></div>
<div><span class="big">{fmt.money(st.invested_ars)}</span><small>puestos a rendir</small></div>
<div><span class="big">{sum(1 for e in st.log if e.get("what") == "ejecutada")}</span><small>operaciones confirmadas</small></div></div>
<p class="mute">Pisos vigilados: {html.escape(', '.join(f'{s} {fmt.money(v)}' for s, v in st.floors.items()) or 'ninguno')} · Reservado: {fmt.money(st.reserved_ars)}</p>
<form method="post" action="/reset"><button>Reiniciar la demo</button></form></div>
</div>
<div class="card" style="margin-top:14px"><h2>Registro (auditable)</h2><div class="wrap"><table>{log_rows or '<tr><td>Sin movimientos todavía.</td></tr>'}</table></div></div>
</main></body></html>"""


def _back(message: str) -> RedirectResponse:
    global flash
    flash = message
    return RedirectResponse("/", status_code=303)


@app.post("/persona", dependencies=[Depends(guard)])
def set_persona(persona: Annotated[str, Form()]) -> RedirectResponse:
    try:
        return _back(the_bot().set_persona(None if persona == "real" else persona))
    except IOLError as e:
        return _back(f"IOL no responde: {e}")


@app.post("/scenario", dependencies=[Depends(guard)])
def scenario(name: Annotated[str, Form()], day: Annotated[str | None, Form()] = None,
             item: Annotated[str | None, Form()] = None) -> RedirectResponse:
    try:
        return _back(the_bot().run_scenario(name, date.fromisoformat(day) if day else None, item))
    except IOLError as e:
        return _back(f"IOL no responde: {e}")


@app.post("/tick", dependencies=[Depends(guard)])
def tick() -> RedirectResponse:
    try:
        sent = the_bot().tick()
    except IOLError as e:
        return _back(f"IOL no responde: {e}")
    return _back(f"Revisión hecha: {sent} aviso(s) enviado(s)." if sent else "Revisión hecha: nada que avisar ahora.")


@app.post("/reset", dependencies=[Depends(guard)])
def reset() -> RedirectResponse:
    b = the_bot()
    with b.lock:
        st = b.state
        st.events, st.snoozed, st.concepts_seen, st.pending, st.chat = {}, {}, [], {}, []
        st.floors, st.reserved_ars, st.invested_ars, st.log = {}, 0.0, 0.0, []
        st.save()
    return _back("Demo reiniciada. El perfil y el chat de Telegram se conservan.")


@app.get("/health")
def health() -> dict[str, object]:
    """Estado del servicio, versión deployada (la carga scripts/redeploy.sh) y autochequeo del arranque."""
    estado: dict[str, object] = {}
    if bot is not None:
        st = bot.state
        estado = {"chat_conectado": st.chat_id is not None, "onboarding_completo": b_done(st.answers), "consentimiento": "consentimiento" in st.answers,
                  "usuario": st.persona or "cuenta real", "entradas_en_registro": len(st.log)}
    return {"status": "ok", "version": os.environ.get("PROA_VERSION", "desconocida"), "arranque": STARTED,
            "checks": checks, "estado": estado}
