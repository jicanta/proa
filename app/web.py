"""Panel en vivo de Proa. Levanta también el bot (long polling) y el loop proactivo.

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
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

from app import actions, calendar_events, fmt, iol_mcp, personas, trace  # noqa: E402
from app.bot import Bot  # noqa: E402
from app.channels.telegram import Telegram, TelegramError  # noqa: E402
from app.iol_rest import IOLError, IOLRest  # noqa: E402
from app.writer import CONCEPTS  # noqa: E402

log = logging.getLogger("proa.web")
bot: Bot | None = None
flash = ""  # último resultado de una acción del panel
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


PAGE = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Proa · panel en vivo</title><style>
:root{--bg:#f4f6f8;--card:#fff;--ink:#12151b;--mute:#5d6573;--line:#e2e6ec;--accent:#0b7a5c;--soft:#e7f5f0;
--api:#1d5fd1;--mcp:#7a3fd1;--claude:#c2571a;--regla:#0b7a5c;--telegram:#1787b8;--usuario:#5d6573;--orden:#b3261e;--externo:#8a6d00}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0e1116;--card:#171b22;--ink:#eceff3;--mute:#98a1af;--line:#272d38;--accent:#3ccfa0;--soft:#12261f;
--api:#6ea2ff;--mcp:#b58cff;--claude:#ff9d5c;--regla:#3ccfa0;--telegram:#5cc4f0;--usuario:#98a1af;--orden:#ff8078;--externo:#e0c04a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1280px;margin:0 auto;padding:18px 16px 50px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px}
h1{font-size:24px;margin:0;letter-spacing:-.01em}h1 small{font-size:14px;font-weight:500;color:var(--mute);margin-left:8px}
h2{font-size:12px;margin:0 0 10px;color:var(--mute);font-weight:700;text-transform:uppercase;letter-spacing:.07em}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chip{font-size:12px;padding:4px 10px;border-radius:99px;border:1px solid var(--line);background:var(--card);white-space:nowrap}
.chip.ok::before{content:"● ";color:var(--accent)}.chip.off::before{content:"● ";color:var(--orden)}
.pipe{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin-bottom:14px}
.step{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;transition:border-color .3s,background .3s}
.step.hot{border-color:var(--accent);background:var(--soft)}
.step b{display:block;font-size:14px}.step span{display:block;font-size:12px;color:var(--mute);min-height:34px}
.step i{font-style:normal;font-size:24px;font-weight:700;display:block;margin-top:4px;font-variant-numeric:tabular-nums}
.step u{text-decoration:none;font-size:11px;color:var(--mute)}
.cols{display:grid;grid-template-columns:minmax(300px,440px) 1fr;gap:14px;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:14px}
#flash{border-color:var(--accent);background:var(--soft);display:none;font-weight:500}
.warn{border-color:var(--orden)}
button{font:inherit;padding:9px 13px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;margin:0 6px 8px 0}
button:hover{border-color:var(--accent)}button.go{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) button.go{color:#06231a}}
button.on{outline:2px solid var(--accent);outline-offset:1px;font-weight:600}button:disabled{opacity:.5;cursor:wait}
select{font:inherit;padding:8px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--ink);margin:0 6px 8px 0;max-width:100%}
form{display:inline}.row{margin-bottom:4px}p{margin:6px 0}.mute{color:var(--mute);font-size:13px}
.dim{display:grid;grid-template-columns:104px 1fr 34px;gap:10px;align-items:center;margin:7px 0}.dim span{color:var(--mute);font-size:13px}
.track{height:8px;background:var(--line);border-radius:9px;overflow:hidden}.fill{height:100%;background:var(--accent);transition:width .6s}
.arch{font-size:20px;font-weight:700;margin-bottom:6px}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.kpis b{font-size:22px;display:block;font-variant-numeric:tabular-nums}.kpis small{color:var(--mute)}
#feed{list-style:none;margin:0;padding:0;max-height:74vh;overflow:auto}
#feed li{display:grid;grid-template-columns:62px 92px 1fr auto;gap:10px;padding:8px 4px;border-top:1px solid var(--line);align-items:baseline;animation:in .5s}
#feed li:first-child{border-top:0}@keyframes in{from{background:var(--soft)}to{background:transparent}}
.t{color:var(--mute);font-size:12px;font-variant-numeric:tabular-nums}.ms{color:var(--mute);font-size:12px;white-space:nowrap}
.tag{font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;border:1px solid currentColor;text-align:center;white-space:nowrap}
.api{color:var(--api)}.mcp{color:var(--mcp)}.claude{color:var(--claude)}.regla{color:var(--regla)}.telegram{color:var(--telegram)}.usuario{color:var(--usuario)}.orden{color:var(--orden)}.externo{color:var(--externo)}
.what b{font-weight:600;word-break:break-word}.what small{display:block;color:var(--mute);word-break:break-word}
.empty{color:var(--mute);padding:14px 4px}
@media (max-width:900px){.pipe{grid-template-columns:repeat(2,1fr)}.cols{grid-template-columns:1fr}#feed li{grid-template-columns:56px 84px 1fr}.ms{display:none}}
</style></head><body><main>
<header><h1>⛵ Proa <small>el agente de IOL que te escribe primero</small></h1><div class="chips" id="chips"></div></header>

<section class="pipe">
<div class="step" data-k="api"><b>1 · Lee tu cuenta</b><span>Saldos, posiciones, precios y tasas</span><i>0</i><u>llamadas a la API de IOL</u></div>
<div class="step" data-k="regla"><b>2 · Detecta</b><span>Reglas en código, con umbrales según tu perfil</span><i>0</i><u>reglas evaluadas</u></div>
<div class="step" data-k="claude"><b>3 · Redacta</b><span>Claude escribe; el código valida cada texto</span><i>0</i><u>textos de Claude</u></div>
<div class="step" data-k="telegram"><b>4 · Te escribe</b><span>Por chat, con botones</span><i>0</i><u>mensajes enviados</u></div>
<div class="step" data-k="mcp"><b>5 · Conversa y protege</b><span>Claude consulta las tools del MCP de IOL</span><i>0</i><u>llamadas al MCP de IOL</u></div>
<div class="step" data-k="orden"><b>6 · Vos confirmás</b><span>Recién ahí IOL ejecuta</span><i>0</i><u>operaciones confirmadas</u></div>
</section>

<div class="card" id="flash"></div>
__WARN__
<div class="cols"><div>
<div class="card"><h2>Quién es el usuario</h2><div class="row">__PEOPLE__</div><p class="mute" id="blurb"></p></div>
<div class="card"><h2>Qué pasa (máquina del tiempo)</h2>
<div class="row"><form action="/scenario"><input type="hidden" name="name" value="plata_parada"><button class="go">⏩ Pasan 5 días con la plata quieta</button></form></div>
<div class="row"><form action="/scenario"><input type="hidden" name="name" value="caida"><select name="day">__DROPS__</select><button class="go">⏩ Caída real de __SYMBOL__</button></form></div>
<div class="row"><form action="/scenario"><input type="hidden" name="name" value="suba"><button class="go">⏩ Suba fuerte</button></form></div>
<div class="row"><form action="/scenario"><input type="hidden" name="name" value="inactivo"><button class="go">⏩ Pasa un mes sin operar</button></form></div>
<div class="row"><form action="/scenario"><input type="hidden" name="name" value="calendario"><select name="item">__DATES__</select><button class="go">⏩ Fecha de calendario</button></form></div>
<div class="row"><form action="/tick"><button>Revisar la cuenta ahora</button></form><form action="/reset"><button>Reiniciar la demo</button></form><form action="/lock"><button>🔒 Fijar o liberar el chat</button></form></div>
<p class="mute">El panel no inventa eventos: mueve la fecha que ve Proa y corre las mismas reglas de siempre. Las caídas y las fechas son reales.</p></div>
<div class="card"><h2>Perfil</h2><div class="arch" id="arch"></div><div id="dims"></div>
<p class="mute">De 0 a 100. Sale 70% de lo que el usuario hace y 30% de lo que dice, y cambia con cada respuesta.</p></div>
<div class="card"><h2>Impacto</h2><div class="kpis" id="kpis"></div></div>
</div><div>
<div class="card"><h2>Actividad en vivo: qué hace Proa por dentro</h2><ul id="feed"><li class="empty">Esperando actividad…</li></ul></div>
</div></div>
</main><script>
const LABEL={api:"API IOL",mcp:"MCP IOL",claude:"Claude",regla:"Regla",telegram:"Telegram",usuario:"Usuario",orden:"Orden",externo:"Dato externo"};
let last=0,first=true;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function render(d){
  document.getElementById("chips").innerHTML=d.chips.map(c=>`<span class="chip ${c.ok?"ok":"off"}">${esc(c.text)}</span>`).join("");
  document.querySelectorAll(".step").forEach(el=>{const n=d.totals[el.dataset.k]||0,i=el.querySelector("i");
    if(!first&&String(n)!==i.textContent){el.classList.add("hot");setTimeout(()=>el.classList.remove("hot"),1800)}i.textContent=n});
  document.querySelectorAll("button[data-p]").forEach(b=>b.classList.toggle("on",b.dataset.p===d.persona));
  document.getElementById("blurb").textContent=d.blurb;
  document.getElementById("arch").textContent=d.profile.arquetipo;
  document.getElementById("dims").innerHTML=d.profile.dims.map(x=>`<div class="dim"><span>${esc(x[0])}</span><div class="track"><div class="fill" style="width:${x[1]}%"></div></div><b>${x[1]}</b></div>`).join("");
  document.getElementById("kpis").innerHTML=d.kpis.map(k=>`<div><b>${esc(k[0])}</b><small>${esc(k[1])}</small></div>`).join("");
  const f=document.getElementById("flash");if(d.flash){f.textContent=d.flash;f.style.display="block"}
  if(d.feed.length){const ul=document.getElementById("feed");if(ul.querySelector(".empty"))ul.innerHTML="";
    for(const e of d.feed){const li=document.createElement("li");
      li.innerHTML=`<span class="t">${e.t}</span><span class="tag ${e.kind}">${LABEL[e.kind]||e.kind}</span><span class="what"><b>${esc(e.title)}</b><small>${esc(e.detail)}</small></span><span class="ms">${e.ms!=null?e.ms+" ms":""}</span>`;
      ul.prepend(li);last=Math.max(last,e.id)}
    while(ul.children.length>150)ul.lastChild.remove()}
  first=false}
async function tick(){try{const r=await fetch("/api/state?after="+last);if(r.ok)render(await r.json())}catch(e){}}
document.querySelectorAll("form").forEach(f=>f.addEventListener("submit",async ev=>{ev.preventDefault();
  const b=f.querySelector("button");b.disabled=true;
  try{await fetch(f.getAttribute("action"),{method:"POST",body:new FormData(f)})}finally{b.disabled=false;tick()}}));
setInterval(tick,1200);tick();
</script></body></html>"""


@app.get("/", response_class=HTMLResponse, dependencies=[Depends(guard)])
def panel() -> str:
    b = the_bot()
    try:
        drops = personas.replay_candidates(b.real_snapshot().price_history.get(personas.SYMBOL, []))
        dates = b.upcoming()[:10]
    except IOLError:
        drops, dates = [], []
    names = {"aguinaldo": "aguinaldo", "trimestre": "cierre de trimestre", "elecciones": "elecciones",
             "resultados": "resultados de", "cobro": "cobro de"}
    people = "".join(f'<form action="/persona"><input type="hidden" name="persona" value="{pid}">'
                     f'<button data-p="{pid}">{html.escape(label)}</button></form>'
                     for pid, label in [("real", "Cuenta real del simulador")] + [(k, p.name) for k, p in personas.PERSONAS.items()])
    warn = "" if actions.trading_enabled() else ('<div class="card warn">Ejecución deshabilitada: falta PROA_TRADING=simulador. '
                                                 "Los avisos y las simulaciones funcionan; confirmar una operación va a fallar.</div>")
    return (PAGE.replace("__PEOPLE__", people).replace("__WARN__", warn).replace("__SYMBOL__", personas.SYMBOL)
            .replace("__DROPS__", "".join(f'<option value="{e.bottom.isoformat()}">{fmt.day(e.bottom)} · bajó {fmt.pct(abs(e.drop))}</option>' for e in drops))
            .replace("__DATES__", "".join(
                f'<option value="{html.escape(calendar_events.item_key(i))}">{fmt.day(i.day)} · {names.get(i.kind, i.kind)}'
                f'{" " + html.escape(i.symbol) if i.symbol else ""}</option>' for i in dates)))


@app.get("/api/state", dependencies=[Depends(guard)])
def api_state(after: int = 0) -> dict[str, object]:
    """Lo que el panel refresca cada segundo: estado, perfil, impacto y la traza nueva."""
    b = the_bot()
    st, p = b.state, b.state.profile
    mcp = checks.get("iol_mcp_tools") or 0
    return {
        "flash": flash,
        "persona": st.persona or "real",
        "blurb": personas.PERSONAS[st.persona].blurb if st.persona else "Saldo, posiciones y movimientos reales de la cuenta del equipo en el simulador de IOL.",
        "chips": [
            {"ok": bool(checks.get("iol_api")), "text": "API de IOL"},
            {"ok": mcp > 0, "text": f"MCP de IOL · {mcp} tools" if mcp > 0 else "MCP de IOL sin autorizar"},
            {"ok": bool(checks.get("claude_key")), "text": "Claude"},
            {"ok": st.chat_id is not None, "text": f"@{b.username} · chat {'fijado 🔒' if st.locked else 'conectado'}" if st.chat_id is not None else f"@{b.username} · falta /start"},
            {"ok": actions.trading_enabled(), "text": "ejecuta en el simulador" if actions.trading_enabled() else "solo avisa"},
            {"ok": True, "text": f"versión {os.environ.get('PROA_VERSION', 'local')}"},
        ],
        "profile": {"arquetipo": p.archetype, "dims": [["riesgo", round(p.riesgo)], ["temperamento", round(p.temperamento)],
                                                       ["conocimiento", round(p.conocimiento / 3 * 100)],
                                                       ["liquidez", round(p.liquidez)], ["rotación", round(p.rotacion)]]},
        "kpis": [[f"{len(st.concepts_seen)} de {len(CONCEPTS)}", "conceptos aprendidos"],
                 [fmt.money(st.invested_ars), "puestos a rendir"],
                 [str(sum(1 for e in st.log if e.get("what") == "ejecutada")), "operaciones confirmadas"]],
        "totals": dict(trace.TOTALS),
        "feed": trace.since(after),
    }


def _done(message: str) -> dict[str, str]:
    global flash
    flash = message
    return {"message": message}


@app.post("/persona", dependencies=[Depends(guard)])
def set_persona(persona: Annotated[str, Form()]) -> dict[str, str]:
    try:
        return _done(the_bot().set_persona(None if persona == "real" else persona))
    except IOLError as e:
        return _done(f"IOL no responde: {e}")
    except Exception as e:  # noqa: BLE001  (el panel informa el error en vez de quedarse mudo)
        log.exception("Error en el panel")
        return _done(f"Algo falló: {type(e).__name__}. Probá de nuevo.")


@app.post("/scenario", dependencies=[Depends(guard)])
def scenario(name: Annotated[str, Form()], day: Annotated[str | None, Form()] = None,
             item: Annotated[str | None, Form()] = None) -> dict[str, str]:
    try:
        return _done(the_bot().run_scenario(name, date.fromisoformat(day) if day else None, item))
    except IOLError as e:
        return _done(f"IOL no responde: {e}")
    except Exception as e:  # noqa: BLE001  (el panel informa el error en vez de quedarse mudo)
        log.exception("Error en el panel")
        return _done(f"Algo falló: {type(e).__name__}. Probá de nuevo.")


@app.post("/tick", dependencies=[Depends(guard)])
def tick() -> dict[str, str]:
    try:
        sent = the_bot().tick()
    except IOLError as e:
        return _done(f"IOL no responde: {e}")
    return _done(f"Revisión hecha: {sent} aviso(s) enviado(s)." if sent else "Revisión hecha: nada que avisar ahora.")


@app.post("/reset", dependencies=[Depends(guard)])
def reset() -> dict[str, str]:
    b = the_bot()
    with b.lock:
        st = b.state
        st.events, st.snoozed, st.concepts_seen, st.pending, st.chat = {}, {}, [], {}, []
        st.floors, st.reserved_ars, st.invested_ars, st.log = {}, 0.0, 0.0, []
        st.save()
    trace.EVENTS.clear()
    trace.TOTALS.clear()
    return _done("Demo reiniciada. El perfil y el chat de Telegram se conservan.")


@app.post("/lock", dependencies=[Depends(guard)])
def lock() -> dict[str, str]:
    """Fija el chat conectado (para la demo): mientras esté fijado, otro /start no se queda con el chat."""
    b = the_bot()
    with b.lock:
        st = b.state
        if st.chat_id is None:
            return _done("Falta darle /start al bot en Telegram: no hay chat para fijar.")
        st.locked = not st.locked
        st.audit("chat_fijado" if st.locked else "chat_liberado")
        st.save()
    return _done("Chat fijado 🔒: los avisos llegan solo al chat conectado ahora y otro /start no lo cambia."
                 if st.locked else "Chat liberado: el próximo /start se queda con el chat.")


@app.get("/health")
def health() -> dict[str, object]:
    """Estado del servicio, versión deployada (la carga scripts/redeploy.sh) y autochequeo del arranque."""
    estado: dict[str, object] = {}
    if bot is not None:
        st = bot.state
        estado = {"chat_conectado": st.chat_id is not None, "onboarding_completo": b_done(st.answers),
                  "consentimiento": "consentimiento" in st.answers, "chat_fijado": st.locked, "usuario": st.persona or "cuenta real",
                  "entradas_en_registro": len(st.log)}
    return {"status": "ok", "version": os.environ.get("PROA_VERSION", "desconocida"), "arranque": STARTED,
            "checks": checks, "estado": estado}
