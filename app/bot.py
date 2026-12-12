"""Bot de Proa: conduce los flujos por Telegram (onboarding, avisos, botones, operaciones).

Formato de los callbacks (máx. 64 bytes):
  ob:<pregunta>:<respuesta>      onboarding
  pf:<ok|cauto|arriesgado>       corrección del perfil
  ev:<evento>:<acción>           botón de un aviso
  no:<evento>:<motivo>           motivo de "Ahora no"
  ds:<evento>:<símbolo>          destino de una rotación
  fl:<evento>:<pct>              piso de precio a vigilar
  am:<evento>:<op>:<pct>         monto de una operación
  ok:<pendiente> / ko:<pendiente>  confirmar / cancelar
"""

from __future__ import annotations

import json
import logging
import threading
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from app import actions, benchmarks, calendar_events, fmt, iol_mcp, personas, trace
from app.channels.telegram import Buttons, Telegram, TelegramError
from app.engine import detect
from app.events import Action, Event, Urgency
from app.iol_client import fetch_snapshot
from app.iol_rest import IOLError, IOLRest
from app.profile import Onboarding, Profile, build_profile
from app.snapshot import Currency, Snapshot
from app.state import State, load
from app.universe import BY_SYMBOL, allowed_symbols
from app.watchers import calendar, drawdown, idle_cash, inactivity, rally
from app.writer import chat, polish, render, render_profile

log = logging.getLogger("proa.bot")

ONBOARDING: list[tuple[str, str, list[tuple[str, str]]]] = [
    ("horizonte", "¿Para cuándo pensás usar la plata que invertís?",
     [("En menos de 1 año", "corto"), ("En 1 a 3 años", "medio"), ("En más de 3 años", "largo")]),
    ("ante_caida_20", "Si tu inversión cae 20% en un mes, ¿qué hacés?",
     [("Vendo para no perder más", "vendo"), ("Espero a que se recupere", "espero"),
      ("Compro más: está barata", "compro_mas")]),
    ("conocimiento", "¿Cuánto sabés de inversiones?",
     [("Nada, recién empiezo", "0"), ("Lo básico", "1"), ("Conozco bonos, acciones y CEDEARs", "2"),
      ("Opero seguido", "3")]),
    ("efectivo", "La plata que no tenés invertida, ¿cómo la preferís?",
     [("Quieta, por si la necesito", "parado"), ("Rindiendo y disponible", "money_market")]),
]
CAUCION_MIN = 100_000  # mínimo del simulador (GET /broker/market-data/repos/terms)
SNAPSHOT_TTL = 60


def _rounded(value: Any) -> Any:
    """Montos sin decimales, para que el chat diga los mismos números que los avisos."""
    if isinstance(value, float):
        return round(value) if abs(value) >= 100 else round(value, 4)
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_rounded(v) for v in value]
    return value


def quiet_hours(now: datetime | None = None) -> bool:
    """Silencio nocturno: de 21 a 9, hora de Argentina (UTC-3, sin horario de verano)."""
    hour = (now or datetime.now(timezone(timedelta(hours=-3)))).hour
    return hour >= 21 or hour < 9


def rows(buttons: list[tuple[str, str]], per_row: int = 2) -> Buttons:
    return [buttons[i:i + per_row] for i in range(0, len(buttons), per_row)]


class Bot:
    def __init__(self, tg: Telegram, iol: IOLRest) -> None:
        self.tg, self.iol = tg, iol
        self.state: State = load()
        self.lock = threading.RLock()
        self._snap: tuple[float, Snapshot] | None = None
        self._mcp: tuple[float, str | None] = (0.0, None)
        self.username = ""

    # --- Datos ---------------------------------------------------------------------

    def real_snapshot(self, fresh: bool = False) -> Snapshot:
        if fresh or self._snap is None or time.time() - self._snap[0] > SNAPSHOT_TTL:
            snap = fetch_snapshot(self.iol, extra_symbols=(personas.SYMBOL,))
            snap.benchmarks = benchmarks.fetch()
            snap.calendar = calendar_events.portfolio_items(snap.positions)
            self._snap = (time.time(), snap)
        return self._snap[1]

    def view(self, as_of: date | None = None, skip_days: int = 0) -> Snapshot:
        """La cuenta como la ve Proa: real, o con la historia de la persona demo activa."""
        snap = self.real_snapshot()
        if self.state.persona:
            snap = personas.apply(personas.PERSONAS[self.state.persona], snap, as_of=as_of)
        elif as_of:
            snap = snap.replay(as_of)
        if skip_days:
            snap = snap.model_copy(deep=True)
            snap.as_of += timedelta(days=skip_days)
        return snap

    def _ask_claude(self, question: str, history: list[dict[str, str]], event: Event | None = None) -> str:
        """Chat con Claude. Si el MCP de IOL está autorizado, Claude consulta sus tools en vivo."""
        if time.time() - self._mcp[0] > 600:
            self._mcp = (time.time(), iol_mcp.access_token())
        # Con una persona demo, la cuenta sale del contexto: el MCP devolvería la cuenta real.
        tools = iol_mcp.MARKET_TOOLS + (iol_mcp.ACCOUNT_TOOLS if self.state.persona is None else [])
        return chat(self._context(event), self.state.profile, history, question,
                    mcp_token=self._mcp[1], mcp_tools=tools)

    # --- Envío ---------------------------------------------------------------------

    def say(self, text: str, buttons: Buttons | None = None) -> None:
        if self.state.chat_id is None:
            log.warning("Nadie le dio /start al bot todavía: no hay a quién escribirle")
            return
        try:
            self.tg.send(self.state.chat_id, text, buttons)
            trace.add("telegram", "Mensaje enviado", text.replace("\n", " ")[:90] + (f" · {sum(len(r) for r in buttons)} botones" if buttons else ""))
        except TelegramError as e:
            log.error("No se pudo enviar: %s", e)

    def send_event(self, event: Event, snap: Snapshot) -> None:
        st = self.state
        trace.add("regla", f"Regla cumplida: {event.kind.replace('_', ' ')}",
                  f"{event.facts.get('symbol') or event.facts.get('tipo') or ''} · impacto {fmt.money(event.impact_ars)} · perfil {st.profile.archetype}")
        template = render(event, st.profile, st.concepts_seen)
        text = polish(template, st.profile, allowed_symbols(snap))
        st.events[event.id] = event
        if event.concept and event.concept not in st.concepts_seen:
            st.concepts_seen.append(event.concept)
        st.audit("aviso", kind=event.kind, key=event.key, llm=text != template, facts=event.facts)
        self.say(text, rows([(a.label, f"ev:{event.id}:{a.id}") for a in event.actions]))
        st.save()

    # --- Disparadores (panel de operador y loop proactivo) ---------------------------

    def tick(self) -> int:
        """Revisión proactiva sobre la cuenta real. Devuelve cuántos avisos mandó."""
        with self.lock:
            if self.state.chat_id is None:
                return 0
            snap = self.view()
            sent = 0
            for event in detect(snap, self.state):
                self.send_event(event, snap)
                # Un aviso de calendario se manda una sola vez por fecha; el resto, una vez por día.
                until = (date.fromisoformat(event.facts["fecha"]) if event.kind == "calendario"
                         else snap.as_of + timedelta(days=30) if event.kind == "inactividad" else snap.as_of)
                self.state.snoozed[event.key] = (until + timedelta(days=1)).isoformat()
                sent += 1
            sent += self._check_floors(snap)
            self.state.save()
            return sent

    def _check_floors(self, snap: Snapshot) -> int:
        sent = 0
        for symbol, floor in list(self.state.floors.items()):
            try:
                price = float(self.iol.get(f"/broker/market-data/{symbol}/quote", market="BCBA", term="T1")["prices"]["current"])
            except (IOLError, KeyError, TypeError):
                continue
            if price <= floor:
                del self.state.floors[symbol]
                self.send_event(Event(kind="piso", key=f"piso:{symbol}", urgency=Urgency.ALTA,
                                      facts={"symbol": symbol, "precio": price, "piso": floor},
                                      actions=[Action(id="vender_parte", label="Vender una parte"),
                                               Action(id="mantener", label="Mantener")]), snap)
                sent += 1
        return sent

    def upcoming(self) -> list:
        """Próximas fechas de calendario para esta cuenta (fijas + de la cartera)."""
        snap = self.view()
        return calendar_events.upcoming(snap.as_of, snap.calendar)

    def run_scenario(self, name: str, day: date | None = None, item: str | None = None) -> str:
        """Escenarios del panel de operador. Devuelve un texto de estado para el panel."""
        with self.lock:
            st = self.state
            if st.chat_id is None:
                return "Falta darle /start al bot en Telegram."
            if name == "plata_parada":
                snap = self.view(skip_days=5)
                events = idle_cash.check(snap, st.profile, st.reserved_ars)
                label = "plata parada (avanzando 5 días)"
            elif name == "caida":
                bars = self.real_snapshot().price_history.get(personas.SYMBOL, [])
                candidates = personas.replay_candidates(bars)
                if not candidates:
                    return "No hay caídas reales para reproducir."
                day = day or candidates[0].bottom
                snap = self.view(as_of=day)
                events = drawdown.check(snap, st.profile, st.reserved_ars)
                label = f"caída real de {personas.SYMBOL} del {fmt.day(day)}"
            elif name == "suba":
                snap = self.view()
                events = rally.check(snap, st.profile, st.reserved_ars)
                label = "suba fuerte"
            elif name == "inactivo":
                gone = inactivity.days_inactive(self.view())
                skip = max(0, inactivity.INACTIVE_DAYS + 1 - (gone or 0))  # viaja hasta que pase un mes sin operar
                snap = self.view(skip_days=skip)
                events = inactivity.check(snap, st.profile, st.reserved_ars)
                label = "un mes sin operar" + (f" (avanzando {skip} días)" if skip else "")
            elif name == "calendario":
                chosen = next((i for i in self.upcoming() if calendar_events.item_key(i) == item), None)
                if chosen is None:
                    return "Esa fecha ya no está en el calendario."
                today = self.view().as_of
                lead = calendar_events.LEAD_DAYS.get(chosen.kind, 0)
                skip = max(0, (chosen.day - today).days - lead)  # viaja al primer día en que el aviso vale
                snap = self.view(skip_days=skip)
                event = calendar.build(chosen, snap, st.profile, st.reserved_ars)
                events = [event] if event else []
                label = f"{chosen.kind} del {fmt.day(chosen.day)}" + (f" (avanzando {skip} días)" if skip else "")
            else:
                return f"Escenario desconocido: {name}"
            if st.persona:  # con una persona demo, el escenario habla de su activo
                events.sort(key=lambda e: e.facts.get("symbol") != personas.SYMBOL)
            if not events:
                trace.add("regla", "Regla NO cumplida: Proa no escribe", f"{label} · perfil {st.profile.archetype}")
                st.audit("sin_aviso", escenario=name, perfil=st.profile.archetype)
                st.save()
                if name in ("caida", "suba") and not snap.positions:
                    return ("La cuenta real del simulador no tiene posiciones, así que no hay caída ni suba que avisar. "
                            "Elegí a Sofi o a Tomi para este escenario.")
                if name == "inactivo":
                    return (f"Escenario {label}: este usuario no venía operando seguido, así que para Proa no es un bache "
                            "y no manda aviso.")
                return f"Escenario {label}: para este perfil ({st.profile.archetype}) Proa decide no mandar aviso."
            self.send_event(events[0], snap)
            return f"Enviado: {label}."

    def set_persona(self, persona_id: str | None) -> str:
        with self.lock:
            st = self.state
            st.persona = persona_id if persona_id in personas.PERSONAS else None
            st.events, st.snoozed, st.concepts_seen, st.pending, st.chat = {}, {}, [], {}, []
            snap = self.view()
            onboarding = personas.PERSONAS[st.persona].onboarding if st.persona else self._onboarding()
            st.profile = build_profile(snap, onboarding)
            st.audit("persona", persona=st.persona or "cuenta real", arquetipo=st.profile.archetype)
            st.save()
            self._send_profile()
            return f"Perfil activo: {personas.PERSONAS[st.persona].name if st.persona else 'cuenta real'}."

    # --- Onboarding y perfil ---------------------------------------------------------

    def _onboarding(self) -> Onboarding | None:
        a = self.state.answers
        if not all(key in a for key, _, _ in ONBOARDING):
            return None
        return Onboarding(horizonte=a["horizonte"], ante_caida_20=a["ante_caida_20"],
                          conocimiento=int(a["conocimiento"]), efectivo=a["efectivo"])

    def _ask(self, step: int) -> None:
        key, question, options = ONBOARDING[step]
        self.say(f"({step + 1}/{len(ONBOARDING)}) {question}",
                 [[(label, f"ob:{key}:{value}")] for label, value in options])

    def _send_profile(self) -> None:
        self.say(render_profile(self.state.profile),
                 [[("Sí, soy así", "pf:ok")], [("Soy más cauto", "pf:cauto"), ("Soy más arriesgado", "pf:arriesgado")]])

    def _profile_line(self) -> str:
        p = self.state.profile
        return (f"Tu perfil ahora: {p.archetype}\n"
                f"riesgo {p.riesgo:.0f} · temperamento {p.temperamento:.0f} · conocimiento {p.conocimiento / 3 * 100:.0f} · "
                f"liquidez {p.liquidez:.0f} · rotación {p.rotacion:.0f}\n(todo de 0 a 100)")

    # --- Entrada ---------------------------------------------------------------------

    def handle(self, update: dict[str, Any]) -> None:
        with self.lock:
            try:
                if "callback_query" in update:
                    self._on_callback(update["callback_query"])
                elif "message" in update and update["message"].get("text"):
                    self._on_message(update["message"])
            except IOLError as e:
                log.error("IOL: %s", e)
                self.say("No pude hablar con IOL en este momento. Probá de nuevo en un rato.")
            except Exception:  # un update roto no puede tirar el bot
                log.exception("Error manejando un update")
                self.say("Algo falló de mi lado con ese paso. Probá de nuevo.")
            try:
                self.state.save()
            except OSError:
                log.exception("No se pudo guardar el estado")

    def _on_message(self, msg: dict[str, Any]) -> None:
        st, text = self.state, msg["text"].strip()
        chat_id = msg["chat"]["id"]
        trace.add("usuario", "Escribió", text[:70])
        if text.startswith("/start"):
            if st.locked and st.chat_id not in (None, chat_id):  # chat fijado desde el panel: nadie más lo toma
                self.tg.send(chat_id, "Proa está en una demo en vivo en este momento. Probá de nuevo en un rato 🙌")
                return
            st.chat_id = chat_id
            st.answers, st.persona = {}, None
            self.say("Hola, soy Proa 👋\n\nMiro tu cuenta de IOL y te escribo yo cuando pasa algo que importa: "
                     "plata quieta, una caída, una suba, una fecha. Te lo cuento con tus números y vos decidís.\n\n"
                     "Antes de empezar:\n"
                     "• Te doy información y opciones generales. No es asesoramiento ni una recomendación de inversión "
                     "(Ley 26.831 y normas de la CNV).\n"
                     "• Puedo equivocarme. Ante una diferencia, vale lo que ves en tu cuenta de IOL.\n"
                     "• Vos decidís y confirmás cada operación: nada se ejecuta solo.\n"
                     "• Para funcionar, proceso datos de tu cuenta con servicios de terceros: Claude (de Anthropic, en "
                     "EE.UU.) para redactar y Telegram para escribirte.",
                     [[("Acepto y empiezo", "ob:consentimiento:si")]])
            return
        if st.chat_id != chat_id:
            return  # un solo usuario: la cuenta del equipo
        if text.startswith("/perfil"):
            self.say(self._profile_line())
        elif text.startswith("/revisar"):
            if not self.tick():
                self.say("Revisé tu cuenta y no hay nada que valga un aviso ahora.")
        else:
            self.tg.typing(chat_id)
            answer = self._ask_claude(text, st.chat)
            st.chat += [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
            st.chat = st.chat[-12:]
            self.say(answer)

    def _context(self, event: Event | None = None) -> str:
        snap = self.view()
        ctx: dict[str, Any] = {
            "fecha": snap.as_of.isoformat(),
            "efectivo_ars": snap.cash_available(Currency.ARS),
            "efectivo_usd": snap.cash_available(Currency.USD),
            "posiciones": [{"activo": p.symbol, "cantidad": p.quantity, "precio_compra": p.avg_price,
                            "precio_hoy": p.last_price, "ganancia_pct": round(p.gain_pct, 4)} for p in snap.positions],
            "tasas": [{"opcion": r.label, "tna": r.tna} for r in snap.rates],
            "tasas_de_referencia_fuera_de_iol": [{"entidad": r.label, "tna": r.tna} for r in snap.benchmarks],
            "inflacion_mensual": 0.022,
            "proximas_fechas": [{"fecha": i.day.isoformat(), "que": i.kind, "activo": i.symbol, "detalle": i.detail}
                                for i in calendar_events.upcoming(snap.as_of, snap.calendar, days=90)],
        }
        last = event or (list(self.state.events.values())[-1] if self.state.events else None)
        if last:
            ctx["ultimo_aviso"] = {"tipo": last.kind, "datos": last.facts}
        return json.dumps(_rounded(ctx), ensure_ascii=False, default=str)

    def _on_callback(self, cq: dict[str, Any]) -> None:
        st = self.state
        self.tg.answer(cq["id"])
        if st.chat_id is None:
            st.chat_id = cq["message"]["chat"]["id"]
        if cq["message"]["chat"]["id"] != st.chat_id:
            return  # un solo usuario: los botones de un chat que ya no está conectado no hacen nada
        trace.add("usuario", "Tocó un botón", cq.get("data", "").split(":")[-1].replace("_", " "))
        kind, _, rest = cq.get("data", "").partition(":")
        parts = rest.split(":")
        if kind == "ob":
            self._cb_onboarding(parts[0], parts[1])
        elif kind == "pf":
            self._cb_profile(parts[0])
        elif kind in ("ok", "ko"):
            self._cb_confirm(kind == "ok", parts[0])
        else:
            event = st.events.get(parts[0])
            if event is None:
                self.say("Ese aviso ya venció. Si querés, escribime /revisar.")
            elif kind == "ev":
                self._cb_event(event, parts[1])
            elif kind == "no":
                self._cb_not_now(event, parts[1])
            elif kind == "ds":
                self._cb_destination(event, parts[1])
            elif kind == "fl":
                self._cb_floor(event, float(parts[1]))
            elif kind == "am":
                self._cb_amount(event, parts[1], float(parts[2]))

    def _cb_onboarding(self, key: str, value: str) -> None:
        st = self.state
        if key == "consentimiento":
            st.answers[key] = datetime.now(timezone.utc).isoformat(timespec="seconds")  # queda registrado cuándo aceptó
            st.audit("consentimiento", aceptado=True)
            self.say("Gracias. Ahora, 4 preguntas rápidas para conocerte.")
        else:
            st.answers[key] = value
        step = next((i for i, (k, _, _) in enumerate(ONBOARDING) if k not in st.answers), None)
        if step is not None:
            self._ask(step)
            return
        st.profile = build_profile(self.view(), self._onboarding())
        st.audit("onboarding", respuestas=st.answers, arquetipo=st.profile.archetype)
        self._send_profile()

    def _cb_profile(self, answer: str) -> None:
        p = self.state.profile
        if answer == "cauto":
            p.update("riesgo", 0, manual=True)
            p.update("temperamento", 0, manual=True)
        elif answer == "arriesgado":
            p.update("riesgo", 100, manual=True)
            p.update("temperamento", 100, manual=True)
        self.state.audit("correccion_perfil", respuesta=answer, arquetipo=p.archetype)
        head = "Perfecto, arranco con eso." if answer == "ok" else "Anotado, lo corregí."
        self.say(f"{head} Voy a ir ajustándolo con lo que hagas.\n\n{self._profile_line()}\n\n"
                 "Te escribo cuando pase algo que importe. También podés preguntarme lo que quieras.")

    # --- Botones de un aviso ---------------------------------------------------------

    def _cb_event(self, event: Event, action: str) -> None:
        st, f, eid = self.state, event.facts, event.id
        st.audit("toque", kind=event.kind, accion=action)
        if action == "explicar":
            if st.chat_id:
                self.tg.typing(st.chat_id)
            question = "Explicame más sobre este aviso: qué significa para mí y qué opciones tengo."
            answer = self._ask_claude(question, [], event)
            st.chat = [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
            self.say(answer, rows([(a.label, f"ev:{eid}:{a.id}") for a in event.actions if a.id != "explicar"]))
        elif action == "ahora_no":
            if event.kind == "plata_parada":
                reasons = [("La voy a usar pronto", "pronto"), ("No me interesa invertirla", "nunca"),
                           ("Avisame más tarde", "luego")]
            else:
                reasons = [("Estoy cómodo así", "comodo"), ("Avisame más tarde", "luego")]
            self.say("Dale. ¿Me contás por qué? Así aprendo cuándo vale la pena escribirte.",
                     [[(label, f"no:{eid}:{reason}")] for label, reason in reasons])
        elif action == "simular":
            self._simulate_caucion(event, f["monto"])
        elif action == "hacer":
            self.say(f"¿Cuánto querés poner a rendir de tus {fmt.money(f['monto'])}? Antes de elegir, pensá cuánta "
                     "plata podés necesitar pronto.",
                     [[("25%", f"am:{eid}:cau:25"), ("50%", f"am:{eid}:cau:50"), ("Todo", f"am:{eid}:cau:100")]])
        elif action == "mantener":
            st.profile.update("temperamento", 100)
            self.say(f"Listo, no tocamos nada. Lo anoto: aguantaste otra caída.\n\n{self._profile_line()}")
        elif action in ("proteger", "asegurar"):
            precio = fmt.money(f["precio_hoy"])
            self.say(f"Puedo vigilar {f['symbol']} y avisarte si baja de un piso, para que decidas con un toque. "
                     f"Hoy está en {precio}. ¿Qué piso querés?",
                     [[("5% abajo", f"fl:{eid}:5"), ("10% abajo", f"fl:{eid}:10"), ("15% abajo", f"fl:{eid}:15")]])
        elif action == "comprar_mas":
            self.say(f"¿Cuánto más querés sumar a {f['symbol']}? Es un porcentaje de lo que ya tenés.",
                     [[("+10%", f"am:{eid}:buy:10"), ("+25%", f"am:{eid}:buy:25"), ("+50%", f"am:{eid}:buy:50")]])
        elif action == "vender_parte":
            self.say(f"¿Qué parte de {f['symbol']} querés vender?",
                     [[("25%", f"am:{eid}:sell:25"), ("50%", f"am:{eid}:sell:50"), ("Todo", f"am:{eid}:sell:100")]])
        elif action == "tomar_ganancia":
            self.say(f"¿Qué parte de {f['symbol']} querés pasar a efectivo? Esa plata queda reservada: "
                     "no te la voy a marcar como plata parada.",
                     [[("25%", f"am:{eid}:cash:25"), ("50%", f"am:{eid}:cash:50"), ("Todo", f"am:{eid}:cash:100")]])
        elif action == "rotar":
            symbols = [s for d in f.get("destinos", []) for s in d["examples"]][:6]
            if not symbols:
                self.say("No encontré un destino adecuado en el universo curado para tu cartera.")
                return
            self.say("¿A dónde querés rotar? Es una lista general de ejemplos, igual para todos: no tiene en cuenta tu "
                     "perfil y no es una recomendación.",
                     rows([(f"{s} · {BY_SYMBOL[s].name}", f"ds:{eid}:{s}") for s in symbols], per_row=1))

    def _cb_not_now(self, event: Event, reason: str) -> None:
        st, today = self.state, date.today()
        days, reply = {
            "pronto": (7, "Perfecto, no te insisto. Si en una semana sigue quieta, te vuelvo a avisar."),
            "nunca": (365, "Entendido: es tu ahorro y lo dejás así. No te aviso más por este saldo."),
            "luego": (3, "Dale, te lo recuerdo en unos días."),
            "comodo": (30, "Perfecto, lo dejo así. Solo te aviso si cambia mucho."),
        }.get(reason, (3, "Dale."))
        st.snoozed[event.key] = (today + timedelta(days=days)).isoformat()
        if event.kind == "plata_parada":
            st.profile.update("liquidez", {"pronto": 80, "nunca": 100}.get(reason, st.profile.liquidez))
        elif reason == "comodo":
            st.profile.update("rotacion", 0)
        st.audit("ahora_no", kind=event.kind, motivo=reason, silencio_dias=days)
        self.say(f"{reply}\n\n{self._profile_line()}")

    def _cb_destination(self, event: Event, symbol: str) -> None:
        if symbol not in BY_SYMBOL:
            return
        self.say(f"¿Qué parte de {event.facts['symbol']} querés rotar a {symbol}?",
                 [[("10%", f"am:{event.id}:r{symbol}:10"), ("25%", f"am:{event.id}:r{symbol}:25"),
                   ("50%", f"am:{event.id}:r{symbol}:50")]])

    def _cb_floor(self, event: Event, pct: float) -> None:
        symbol = event.facts["symbol"]
        position = next((p for p in self.real_snapshot().positions if p.symbol == symbol), None)
        price = position.last_price if position else float(event.facts["precio_hoy"])
        floor = round(round(price * (1 - pct / 100) / 0.05) * 0.05, 2)  # IOL exige múltiplos de $0,05
        if position and iol_mcp.authorized():
            qty = int(position.quantity)
            pid = uuid.uuid4().hex[:8]
            summary = (f"Stop loss en {symbol}: si el precio baja a {fmt.money(floor)} ({fmt.pct(pct / 100, 0)} abajo de hoy), "
                       f"IOL vende tus {qty} unidades al mejor precio disponible.")
            self.state.pending[pid] = {"event": event.id, "kind": event.kind, "summary": summary,
                                       "legs": [{"type": "stop_loss", "symbol": symbol, "trigger": floor, "quantity": qty}]}
            self.say(f"Revisá antes de confirmar:\n\n{summary}\n\nSe crea en el simulador de IOL y lo podés borrar cuando quieras.",
                     [[("✅ Confirmar", f"ok:{pid}"), ("Cancelar", f"ko:{pid}")]])
            return
        self._watch_floor(symbol, floor)

    def _watch_floor(self, symbol: str, floor: float) -> None:
        """Plan B sin MCP: Proa vigila el precio y avisa; no vende nada."""
        self.state.floors[symbol] = floor
        self.state.audit("piso", symbol=symbol, piso=floor)
        self.say(f"Hecho. Si {symbol} baja de {fmt.money(floor)}, te escribo en el momento con las opciones. "
                 "No voy a vender nada sin que lo confirmes.")

    # --- Operaciones: estimar → confirmar → ejecutar en el simulador -------------------

    def _simulate_caucion(self, event: Event, amount: float) -> None:
        tna = next((o["tna"] for o in event.facts.get("opciones", []) if o["id"] == "caucion_1d"), None)
        if tna is None or amount < CAUCION_MIN:
            self.say(f"Para una caución hacen falta al menos {fmt.money(CAUCION_MIN)}.")
            return
        fees = actions.total_fees(actions.estimate_caucion(self.iol, amount))
        interest = amount * tna / 365
        self.say(f"🧮 Simulación con datos reales de hoy\n\n"
                 f"Colocás {fmt.money(amount)} en caución a 1 día al {fmt.pct(tna)} anual.\n"
                 f"Interés de 1 día: {fmt.money(interest)}\n"
                 f"Costos (derechos de mercado e IVA): {fmt.money(fees)}\n"
                 f"Te queda: {fmt.money(interest - fees)} por día\n\n"
                 "Al día siguiente la plata vuelve sola a tu cuenta, con el interés. Todavía no operé nada.",
                 [[("Hacerlo", f"ev:{event.id}:hacer"), ("Ahora no", f"ev:{event.id}:ahora_no")]])

    def _cb_amount(self, event: Event, op: str, pct: float) -> None:
        f = event.facts
        legs: list[dict[str, Any]] = []
        if op == "cau":
            amount = round(f["monto"] * pct / 100, 2)
            if amount < CAUCION_MIN:
                self.say(f"Ese monto es menor al mínimo de una caución ({fmt.money(CAUCION_MIN)}). Elegí un porcentaje mayor.")
                return
            fees = actions.total_fees(actions.estimate_caucion(self.iol, amount))
            tna = next((o["tna"] for o in f.get("opciones", []) if o["id"] == "caucion_1d"), 0)
            legs = [{"type": "caucion", "amount": amount}]
            summary = (f"Caución a 1 día por {fmt.money(amount)} al {fmt.pct(tna)} anual.\n"
                       f"Interés de 1 día: {fmt.money(amount * tna / 365)} · Costos: {fmt.money(fees)}")
        else:
            symbol = f["symbol"]
            position = next((p for p in self.real_snapshot().positions if p.symbol == symbol), None)
            if position is None:
                self.say(f"No tenés {symbol} en la cuenta del simulador, así que no hay nada para operar.")
                return
            if op == "buy":
                notional = round(position.value * pct / 100, 2)
                _, cost = actions.order_costs(actions.estimate_order(self.iol, symbol, "buy", notional=notional))
                legs = [{"type": "order", "symbol": symbol, "side": "buy", "notional": notional, "temp": 100}]
                summary = f"Compra de {symbol} por {fmt.money(notional)}.\nComisión estimada: {fmt.money(cost)}"
            else:
                qty = max(1, int(position.quantity * pct / 100))
                proceeds, sell_cost = actions.order_costs(actions.estimate_order(self.iol, symbol, "sell", quantity=qty))
                sell = {"type": "order", "symbol": symbol, "side": "sell", "quantity": qty, "amount": proceeds}
                head = f"Venta de {qty} {symbol} por unos {fmt.money(proceeds)}."
                if op == "sell":
                    sell["temp"] = 0 if event.kind in ("antipanico", "piso") else None
                    legs = [sell]
                    summary = f"{head}\nComisión estimada: {fmt.money(sell_cost)}"
                elif op == "cash":
                    sell["reserve"] = True
                    legs = [sell]
                    summary = f"{head}\nComisión estimada: {fmt.money(sell_cost)}\nLa plata queda reservada en tu cuenta."
                elif op.startswith("r") and op[1:] in BY_SYMBOL:
                    dest = op[1:]
                    budget = round(proceeds - sell_cost, 2)
                    _, buy_cost = actions.order_costs(actions.estimate_order(self.iol, dest, "buy", notional=budget))
                    legs = [sell, {"type": "order", "symbol": dest, "side": "buy", "notional": round(budget - buy_cost, 2)}]
                    summary = (f"Rotación: vendés {qty} {symbol} (unos {fmt.money(proceeds)}) y con eso comprás "
                               f"{dest} ({BY_SYMBOL[dest].name}).\nComisiones estimadas: {fmt.money(sell_cost + buy_cost)}")
                else:
                    return
        pid = uuid.uuid4().hex[:8]
        self.state.pending[pid] = {"event": event.id, "kind": event.kind, "legs": legs, "summary": summary}
        self.say(f"Revisá antes de confirmar:\n\n{summary}\n\nSe ejecuta en el simulador de IOL.",
                 [[("✅ Confirmar", f"ok:{pid}"), ("Cancelar", f"ko:{pid}")]])

    def _cb_confirm(self, confirmed: bool, pid: str) -> None:
        st = self.state
        op = st.pending.pop(pid, None)
        if op is None:
            self.say("Esa operación ya no está pendiente.")
            return
        if not confirmed:
            st.audit("cancelada", resumen=op["summary"])
            self.say("Cancelado. No operé nada.")
            return
        try:
            for leg in op["legs"]:
                if leg["type"] == "stop_loss":
                    if not actions.trading_enabled():
                        raise IOLError("Ejecución deshabilitada: falta PROA_TRADING=simulador")
                    iol_mcp.call_tool("create_stop_loss_or_take_profit", {
                        "asset": leg["symbol"], "market": "BCBA", "type": "stop_loss",
                        "trigger_price": leg["trigger"], "quantity": leg["quantity"]})
                    st.profile.update("temperamento", 60)
                elif leg["type"] == "caucion":
                    actions.place_caucion(self.iol, leg["amount"])
                    st.invested_ars += leg["amount"]
                    st.profile.update("liquidez", 20)
                else:
                    size = {"quantity": leg["quantity"]} if "quantity" in leg else {"notional": leg["notional"]}
                    actions.place_order(self.iol, leg["symbol"], leg["side"], **size)
                    st.profile.update("rotacion", 100)
                    if leg.get("temp") is not None:
                        st.profile.update("temperamento", leg["temp"])
                    if leg.get("reserve"):
                        st.reserved_ars += leg.get("amount", 0)
        except (IOLError, iol_mcp.McpError, iol_mcp.NotAuthorized) as e:
            log.error("Operación rechazada: %s", e)
            st.audit("rechazada", resumen=op["summary"], error=str(e)[:200])
            self.say("IOL rechazó la operación, así que no se ejecutó. "
                     "Puede ser que no tengas ese activo o ese saldo en la cuenta del simulador.")
            return
        self._snap = None
        trace.add("orden", "Ejecutada en el simulador de IOL, con confirmación del usuario", op["summary"].split("\n")[0])
        st.audit("ejecutada", resumen=op["summary"])
        self.say(f"✅ Hecho en el simulador de IOL.\n\n{op['summary']}\n\n{self._profile_line()}")

    # --- Loops -----------------------------------------------------------------------

    def poll_forever(self) -> None:
        offset = 0
        while True:
            try:
                for update in self.tg.updates(offset):
                    offset = update["update_id"] + 1
                    self.handle(update)
            except TelegramError as e:
                log.warning("Telegram: %s", e)
                time.sleep(3)
            except Exception:  # noqa: BLE001  (pase lo que pase, el bot sigue escuchando)
                log.exception("Error inesperado en el loop de Telegram")
                time.sleep(1)

    def tick_forever(self, every: int = 300) -> None:
        """Loop proactivo: solo con la cuenta real (con una persona demo, los avisos los dispara el panel)."""
        while True:
            time.sleep(every)
            if self.state.persona is None and not quiet_hours():  # lo de la noche espera a la mañana
                try:
                    self.tick()
                except Exception as e:  # noqa: BLE001  (el loop proactivo tampoco puede morir)
                    log.warning("tick: %s: %s", type(e).__name__, str(e)[:200])
