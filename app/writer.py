"""Redactor: convierte un Evento en el mensaje que lee el usuario.

Dos pasos:
1. `render`: plantilla determinística. Todos los números salen de `event.facts` (los calculó el código).
2. `polish`: Claude reescribe la plantilla con el tono del perfil. Antes de enviar se valida en código
   que no haya agregado números ni activos. Si falla la validación o la API, se manda la plantilla.
"""

from __future__ import annotations

import logging
import os
import re

import anthropic

from app import fmt, trace
from app.events import Event
from app.profile import Profile
from app.universe import CATEGORY_LABEL

log = logging.getLogger("proa.writer")
MODEL = os.environ.get("PROA_MODEL", "claude-opus-5-5")
DISCLAIMER = "Info educativa: no es asesoramiento ni una recomendación. La decisión es tuya."

# Glosario vivo: cada concepto en versión simple (nivel bajo) y técnica (nivel alto).
CONCEPTS = {
    "inflacion_y_tasa": (
        "📘 Caución: le prestás tu plata a otro inversor por un plazo corto (desde 1 día), con garantía "
        "del mercado, y te la devuelve con intereses. Es como un plazo fijo cortito.",
        "📘 Caución colocadora: préstamo de corto plazo garantizado por BYMA. La TNA se fija al concertar "
        "y cobrás capital más interés al vencimiento.",
    ),
    "volatilidad": (
        "📘 Volatilidad: es cuánto sube y baja un precio. Una acción puede caer fuerte en una semana sin "
        "que la empresa haya cambiado. Mientras no vendas, la pérdida no está realizada: el precio puede "
        "recuperarse o seguir bajando.",
        "📘 Volatilidad: dispersión de los retornos. Una caída dentro del rango histórico del activo no "
        "dice nada nuevo sobre su valor.",
    ),
    "toma_de_ganancias": (
        "📘 Tomar ganancia: vender una parte de algo que subió, para que esa ganancia sea plata tuya "
        "y no solo un número en la pantalla.",
        "📘 Rebalanceo: vender parte de lo que más subió para volver a los pesos objetivo de la cartera. "
        "Realiza ganancia y baja la concentración.",
    ),
    "resultados": (
        "📘 Resultados trimestrales: cada tres meses las empresas cuentan cuánto vendieron y cuánto ganaron. "
        "Si el número sorprende, el precio puede moverse fuerte ese día.",
        "📘 Resultados trimestrales: la reacción del precio depende de la sorpresa frente a lo esperado, "
        "no del resultado en sí.",
    ),
    "costo_de_oportunidad": (
        "📘 Costo de oportunidad: lo que dejás de ganar por tener la plata quieta.",
        "📘 Costo de oportunidad: rendimiento de la mejor alternativa de riesgo similar que no se tomó.",
    ),
}


def _concept(event: Event, profile: Profile, seen: list[str]) -> str:
    if not event.concept or event.concept in seen or event.concept not in CONCEPTS:
        return ""
    simple, technical = CONCEPTS[event.concept]
    return technical if profile.conocimiento >= 2 else simple


def _plata_parada(f: dict) -> str:
    if f["moneda"] == "USD":
        return (f"💵 Tenés {fmt.usd(f['monto'])} sin invertir que vienen de tus propias inversiones "
                "(dividendos, vencimientos o ventas). No son tus dólares de ahorro: es plata que ya "
                "tenías trabajando y quedó quieta.")
    monto, perdida = fmt.money(f["monto"]), fmt.money(f["perdida_mensual"])
    if f["tipo"] == "suave":
        head = (f"💸 Te quedaron {monto} sin invertir hace {f['dias']} días. Es poco, pero no estás "
                f"aprovechando el 100% de tu plata: pierde unos {perdida} por mes contra la inflación.")
    else:
        head = (f"💸 Tenés {monto} sin invertir hace {f['dias_habiles']} días hábiles.\n\n"
                f"Con una inflación de {fmt.pct(f['inflacion_mensual'])} mensual, esa plata pierde unos "
                f"{perdida} de poder de compra por mes.")
    lines = [head]
    opciones, refs = f.get("opciones", [])[:1], f.get("referencias", [])
    tasas = [f"{o['label']} en IOL {fmt.pct(o['tna'])}" for o in opciones]
    if refs:
        tasas.append("fondos de dinero de otras cuentas: " + " · ".join(f"{r['entidad']} {fmt.pct(r['tna'])}" for r in refs)
                     + " (rendimiento del último día, datos de CAFCI)")
    if tasas:
        lines.append("Tasas de referencia de hoy, por año: " + " · ".join(tasas) + ". Cambian todos los días."
                     + (" No son productos iguales: la caución tiene plazo y un mínimo de $100.000; los fondos se "
                        "rescatan en el momento y su rendimiento varía." if refs and opciones else ""))
    for o in opciones:
        gana = o["ganancia_mensual"]
        cubre = gana / f["perdida_mensual"] if f["perdida_mensual"] else 0
        verdict = ("más que la inflación" if cubre >= 1
                   else f"menos que la inflación, pero el {fmt.pct(cubre, 0)} de lo que hoy pierde")
        lines.append(f"Si la tasa de la caución no cambiara, ese saldo rendiría unos {fmt.money(gana)} por mes: {verdict}.")
    return "\n\n".join(lines)


def _antipanico(f: dict, profile: Profile) -> str:
    """Dos mensajes distintos para la misma caída. Las opciones (los botones) son las mismas.

    - "precio": para quien suele aguantar. Una ficha corta de datos, sin contención ni explicaciones.
    - "calma": para el resto. Acompaña: contexto del activo y la propia historia del usuario.
    """
    s, propias = f["symbol"], f.get("historia_propia") or []
    if f.get("enfoque") == "precio":
        g = f["ganancia_desde_compra"]
        ficha = [f"• Hoy cotiza a {fmt.money(f['precio_hoy'])}. El {fmt.day(f['desde'])} cotizaba a "
                 f"{fmt.money(f['precio_antes'])}: bajó {fmt.pct(abs(f['caida']))}.",
                 f"• Tu precio promedio de compra es {fmt.money(f['precio_compra'])}: desde que compraste vas "
                 f"{'+' if g >= 0 else '−'}{fmt.pct(abs(g))}."]
        if f.get("peso"):
            ficha.append(f"• Es el {fmt.pct(f['peso'], 0)} de lo que tenés invertido.")
        aguanto = sum(1 for h in propias if not h["vendio"])
        if aguanto:
            ficha.append(f"• En {aguanto} caída{'s' if aguanto != 1 else ''} fuerte{'s' if aguanto != 1 else ''} anterior"
                         f"{'es' if aguanto != 1 else ''} de {s} no vendiste.")
        return "\n\n".join([f"📊 {s}: dato de precio", "\n".join(ficha),
                              "Que cotice más abajo no dice si va a subir o a seguir bajando."])

    lines = [f"📉 {s} cayó {fmt.pct(abs(f['caida']))} desde el {fmt.day(f['desde'])}. En tu cartera son "
             f"unos {fmt.money(f['perdida_ars'])} menos"
             + (f" ({fmt.pct(f['impacto_cartera'])} del total)." if f.get("impacto_cartera") else ".")]
    if profile.temperamento < 40:
        lines.append("Sé que estas caídas ponen nervioso. No hay apuro: tomate un momento para mirar las opciones antes de decidir.")
    n, r = f["caidas_parecidas_3a"], f["recuperadas"]
    umbral = fmt.pct(abs(f["umbral_parecidas"]), 0)
    if n:
        rec = f", en unos {f['dias_promedio_recuperacion']} días en promedio" if f.get("dias_promedio_recuperacion") else ""
        lines.append(f"Para ponerlo en contexto: en los últimos 3 años {s} tuvo {n} caídas de más de {umbral} y recuperó "
                     f"el precio previo en {r} de ellas{rec}. Lo que pasó antes no anticipa lo que va a pasar.")
    else:
        lines.append(f"En los últimos 3 años {s} no tuvo otra caída de más de {umbral}: es un movimiento fuera de lo común.")
    if propias:
        h = propias[-1]
        if h["vendio"]:
            despues = h.get("variacion_desde_entonces")
            lines.append(f"Ya te pasó algo así: en la caída del {fmt.day(h['fecha'])} vendiste."
                         + (f" Desde ese día, el precio subió {fmt.pct(despues)}." if despues and despues > 0 else ""))
        else:
            lines.append(f"Ya te pasó algo así: en la caída del {fmt.day(h['fecha'])} no vendiste.")
    return "\n\n".join(lines)


def _anti_euforia(f: dict) -> str:
    s = f["symbol"]
    lines = [f"🚀 {s} subió {fmt.pct(f['ganancia_pct'])} desde que la compraste: vas ganando "
             f"{fmt.money(f['ganancia_ars'])}."]
    if f["peso_hoy"] >= 0.99:
        lines.append("Es lo único que tenés invertido: toda tu ganancia depende de un solo activo.")
    elif f["peso_hoy"] - f["peso_al_comprar"] >= 0.01:
        lines.append(f"Hoy pesa {fmt.pct(f['peso_hoy'], 0)} de lo que tenés invertido (cuando la compraste era "
                     f"{fmt.pct(f['peso_al_comprar'], 0)}). Si se da vuelta, te pega más que antes.")
    dests = []
    for d in f.get("destinos", []):
        ej = f" (por ejemplo {', '.join(d['examples'])})" if d["examples"] else ""
        dests.append(f"• {CATEGORY_LABEL.get(d['category'], d['category'])}{ej}. {d['reason']}")
    if dests:
        lines.append("Si querés rotar una parte, estas son categorías generales que se suelen usar para diversificar. "
                     "La lista es la misma para todos: no tiene en cuenta tu perfil, y los activos nombrados son solo "
                     "ejemplos, no una recomendación.\n" + "\n".join(dests))
    return "\n\n".join(lines)


OPTION_TEXT = {
    "mantener": "mantener y no tocar nada",
    "proteger": "proteger con un stop loss (una venta automática si baja de un piso que elegís)",
    "comprar_mas": "comprar más",
    "vender_parte": "vender una parte",
    "asegurar": "asegurar la ganancia con un stop loss",
    "rotar": "rotar una parte a otro activo",
    "tomar_ganancia": "pasar una parte a efectivo",
    "simular": "simular cuánto rendiría",
    "hacer": "ponerla a rendir",
}


def _options(event: Event) -> str:
    """Las opciones del texto son exactamente las de los botones, más la de no hacer nada."""
    ids = [a.id for a in event.actions if a.id in OPTION_TEXT]
    if not ids:
        return ""
    names = [OPTION_TEXT[i] for i in ids]
    if "mantener" not in ids:
        names.append("no hacer nada")  # siempre es una opción válida, y decirlo evita empujar a operar
    return "Tus opciones: " + " · ".join(names) + "."


WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def _when(f: dict) -> str:
    """'el viernes 18/12/2026 (en 6 días)'."""
    from datetime import date as _date
    d = _date.fromisoformat(f["fecha"])
    cuando = "hoy" if f["dias"] == 0 else "mañana" if f["dias"] == 1 else f"en {f['dias']} días"
    return f"el {WEEKDAYS[d.weekday()]} {fmt.day(d)} ({cuando})"


def _calendario(f: dict) -> str:
    tipo = f["tipo"]
    if tipo == "aguinaldo":
        lines = [f"📅 Se paga la {f['detalle']} cuota del aguinaldo {_when(f)}.",
                 "Si vas a sumar plata a tu cuenta, es un buen momento para decidir de antemano qué querés hacer con ella, "
                 "así no queda quieta."]
        if f.get("monto", 0) >= 1000:
            lines.append(f"Hoy ya tenés {fmt.money(f['monto'])} sin invertir.")
        for o in f.get("opciones", [])[:1]:
            lines.append(f"{o['label']} en IOL: hoy paga {fmt.pct(o['tna'])} anual. La tasa cambia todos los días.")
        return "\n\n".join(lines)
    if tipo == "trimestre":
        detalle = " · ".join(f"{p['symbol']} {'+' if p['ganancia_pct'] >= 0 else '−'}{fmt.pct(abs(p['ganancia_pct']))}"
                             for p in f["posiciones"])
        return (f"📅 El trimestre cierra {_when(f)}.\n\nTu cuenta hoy: {fmt.money(f['invertido'])} invertidos y "
                f"{fmt.money(f['efectivo'])} en efectivo.\n\nDesde que compraste cada activo: {detalle}.")
    if tipo == "elecciones":
        return (f"📅 Hay elecciones {f['detalle']} {_when(f)}.\n\nEn las semanas previas a una elección los activos "
                f"argentinos suelen moverse más de lo habitual, para arriba o para abajo.\n\n"
                f"Hoy el {fmt.pct(f['peso_argentina'], 0)} de lo que tenés invertido son activos argentinos.")
    if tipo == "resultados":
        return (f"📅 {f['symbol']} presenta sus resultados trimestrales {_when(f)}. Es una fecha estimada.\n\n"
                f"{f['symbol']} es el {fmt.pct(f['peso'], 0)} de lo que tenés invertido. En esos días el precio suele moverse "
                "más de lo habitual, para arriba o para abajo.")
    if tipo == "cobro":
        que = "queda definido quién cobra el próximo dividendo" if f.get("detalle") == "ex-dividendo" else "tiene un pago"
        return (f"📅 Tu {f['symbol']} {que} {_when(f)}.\n\nCuando la plata entre a tu cuenta te aviso, "
                "para que decidas qué hacer con ella.")
    return ""


def _inactividad(f: dict) -> str:
    lines = [f"👋 Hace {f['dias']} días que no operás, y venías operando seguido: hiciste {f['operaciones_previas']} "
             f"operaciones en los 6 meses anteriores. Tu última operación fue el {fmt.day(f['ultima_operacion'])}."]
    if f["invertido"] and abs(f["cambio_pct"]) >= 0.001:
        sentido = "más" if f["cambio_ars"] >= 0 else "menos"
        partes = " · ".join(f"{p['symbol']} {'+' if p['cambio_pct'] >= 0 else '−'}{fmt.pct(abs(p['cambio_pct']))}" for p in f["posiciones"])
        lines.append(f"Mientras no mirabas: lo que tenés invertido vale {fmt.money(f['invertido'])}, "
                     f"{fmt.money(abs(f['cambio_ars']))} {sentido} que ese día ({partes}).")
    elif f["invertido"]:
        lines.append(f"Lo que tenés invertido vale {fmt.money(f['invertido'])}, casi lo mismo que ese día.")
    if f.get("monto", 0) >= 1000:
        lines.append(f"Además tenés {fmt.money(f['monto'])} sin invertir.")
    return "\n\n".join(lines)


def render(event: Event, profile: Profile, seen: list[str]) -> str:
    """Plantilla determinística. Es también el plan B si Claude no está disponible."""
    f = event.facts
    if event.kind == "plata_parada":
        body = _plata_parada(f)
    elif event.kind == "antipanico":
        body = _antipanico(f, profile)
    elif event.kind == "anti_euforia":
        body = _anti_euforia(f)
    elif event.kind == "calendario":
        body = _calendario(f)
    elif event.kind == "inactividad":
        body = _inactividad(f)
    elif event.kind == "piso":
        body = (f"🛟 {f['symbol']} tocó el piso que me pediste vigilar: está en {fmt.money(f['precio'])} "
                f"(tu piso era {fmt.money(f['piso'])}). Vos decidís qué hacer.")
    else:
        body = str(f.get("texto", ""))
    parts = [body, _options(event), _concept(event, profile, seen), DISCLAIMER]
    return "\n\n".join(p for p in parts if p)


def render_profile(profile: Profile) -> str:
    lines = ["👋 Ya te conozco un poco. Miré tu historial en IOL:"]
    lines += [f"• {e}" for e in profile.evidence[:4]] or ["• Tu cuenta es nueva: voy a ir aprendiendo de lo que hagas."]
    lines.append(f"Para mí sos: {profile.archetype}")
    lines.append("¿Te describe bien?")
    return "\n\n".join(lines)


# --- Claude ------------------------------------------------------------------------

NUM = re.compile(r"\d[\d.,]*\d|\d")
TICKER = re.compile(r"\b[A-Z]{3,5}\d{0,2}D?\b")
NOT_TICKERS = {"IOL", "FCI", "TNA", "BYMA", "USD", "ARS", "CNV", "MEP", "ETF", "FANG", "CEDEAR", "MERVAL"}


def _numbers(text: str) -> set[str]:
    return {m.strip(".,") for m in NUM.findall(text)}


# Lenguaje de recomendación: Proa informa y muestra opciones, no dice qué conviene hacer.
BANNED = re.compile(
    r"\b(te conviene|les conviene|conviene que|lo que conviene|deber[ií]as|ten[eé]s que|te recomiendo|recomendamos|"
    r"te sugiero|sugerimos|lo mejor es|la mejor opci[oó]n|sin duda|seguro que|garantizad[oa]|compr[aá] ya|vend[eé] ya|buena oportunidad|oportunidad de compra|momento de comprar|"
    r"encajan? con tu perfil|ideal para vos|adecuad[oa]s? para tu perfil|seg[uú]n tu perfil)\b",
    re.IGNORECASE)


def validate(original: str, rewritten: str, allowed_symbols: set[str]) -> str | None:
    """Devuelve el motivo del rechazo, o None si el texto es seguro para enviar."""
    banned = BANNED.search(rewritten)
    if banned:
        return f"lenguaje de recomendación: «{banned.group(0)}»"
    extra = _numbers(rewritten) - _numbers(original)
    if extra:
        return f"números que no están en los datos: {sorted(extra)}"
    tickers = {t for t in TICKER.findall(rewritten) if t not in NOT_TICKERS}
    unknown = tickers - allowed_symbols - {t for t in TICKER.findall(original)}
    if unknown:
        return f"activos fuera del universo curado: {sorted(unknown)}"
    if DISCLAIMER not in rewritten:
        return "falta el disclaimer"
    return None


SYSTEM = """Sos Proa, un asistente de inversiones de IOL que le escribe primero al usuario por chat.
Te paso un mensaje ya armado con datos verificados. Reescribilo para esta persona.

Reglas, sin excepción:
- Español rioplatense, cálido y directo. Como un amigo que sabe de finanzas, no como un banco.
- No agregues ni cambies ningún número, fecha, porcentaje ni nombre de activo: usá solo los del mensaje.
- No recomiendes nada: describí opciones. No uses "te conviene", "deberías", "tenés que", "te recomiendo", "lo mejor es" ni imperativos como "comprá" o "vendé".
- No prometas rendimientos.
- Conservá los emojis iniciales, el bloque que empieza con 📘 si existe y la línea final "Info educativa: no es asesoramiento ni una recomendación. La decisión es tuya."
- Si el mensaje trae una línea "Tus opciones:", nombrá esas mismas opciones y ninguna otra: son los botones que va a ver.
- Máximo 12 líneas. Texto plano, sin markdown.
- Si el mensaje compara con otras cuentas (Mercado Pago, Ualá, Balanz, Cocos), conservá los nombres, las tasas, la fuente y la aclaración de que no son productos iguales.
- No digas que es una "oportunidad" ni un buen momento para comprar: contá el dato del precio y nada más.
- Si el mensaje empieza con 📊 es una ficha de datos: mantené el título, la lista con viñetas y un tono neutro y breve. No agregues frases de contención ni explicaciones.
- No digas que algo "encaja" o es "adecuado" para su perfil. Si el mensaje aclara que una lista es general o que los activos son solo ejemplos, conservá esa aclaración.

Adaptá el tono al perfil:
- Conocimiento bajo: frases simples, sin jerga. Conocimiento alto: más preciso y más corto.
- Temperamento nervioso: tranquilizá primero. Holder: andá al grano.
Devolvé solo el mensaje final."""


def polish(template: str, profile: Profile, allowed_symbols: set[str]) -> str:
    """Reescribe con Claude. Si algo falla o no pasa la validación, devuelve la plantilla."""
    if os.environ.get("PROA_LLM", "on") == "off":
        return template
    import time as _time
    t0 = _time.time()
    perfil = (f"Perfil: {profile.archetype}. Conocimiento {profile.conocimiento:.1f} de 3. "
              f"Temperamento {profile.temperamento:.0f} de 100 (0 = nervioso, 100 = aguanta todo).")
    try:
        client = anthropic.Anthropic(timeout=25.0, max_retries=1)  # si Claude tarda, va la plantilla
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=8000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low"},
            system=SYSTEM,
            messages=[{"role": "user", "content": f"{perfil}\n\nMensaje a reescribir:\n\n{template}"}],
        )
    except (anthropic.APIStatusError, anthropic.APIConnectionError) as e:
        log.warning("Claude no disponible (%s): va la plantilla", type(e).__name__)
        return template
    if response.stop_reason == "refusal":
        log.warning("Claude rechazó el pedido: va la plantilla")
        return template
    text = "\n".join(b.text for b in response.content if b.type == "text").strip()
    problem = validate(template, text, allowed_symbols)
    ms = (_time.time() - t0) * 1000
    if problem or not text:
        log.warning("Texto de Claude rechazado (%s): va la plantilla", problem or "vacío")
        trace.add("claude", "Redactó el aviso → RECHAZADO por el validador", f"{problem or 'vacío'}; se envía la plantilla", ms)
        return template
    trace.add("claude", "Redactó el aviso → validado", "sin números, activos ni recomendaciones agregados", ms)
    return text


CHAT_SYSTEM = """Sos Proa, un asistente de inversiones de IOL que conversa por chat con un inversor argentino.

Reglas, sin excepción:
- Español rioplatense, cálido y directo. Máximo 8 líneas, texto plano, sin markdown.
- Usá solo los números y activos que aparecen en el CONTEXTO. Si te falta un dato, decilo: no lo inventes.
- Explicá y mostrá opciones con sus pros y contras. No recomiendes: no uses "te conviene", "deberías", "tenés que", "te recomiendo", "lo mejor es" ni imperativos como "comprá" o "vendé".
- No prometas rendimientos.
- Adaptá el nivel al perfil: con conocimiento bajo, sin jerga y con una comparación cotidiana.
- Terminá con: "Info educativa: no es asesoramiento ni una recomendación. La decisión es tuya."
"""


MCP_HINT = """
Tenés herramientas de IOL en vivo (cotizaciones, historial, tasas de caución, fondos comunes, curvas de
rendimiento, eventos corporativos, simulaciones de renta fija). Usalas cuando la pregunta necesite un dato
que no está en el CONTEXTO: no respondas de memoria sobre precios o tasas. Los números que devuelven esas
herramientas son datos verificados y los podés usar. Para los datos de la cuenta del usuario, mandá el CONTEXTO.
"""
TOOL_BLOCKS = {"mcp_tool_use", "mcp_tool_result"}


def chat(context: str, profile: Profile, history: list[dict[str, str]], question: str,
         mcp_token: str | None = None, mcp_tools: list[str] | None = None) -> str:
    """Respuesta conversacional ("Explicame más" y preguntas libres).

    Con `mcp_token`, Claude consulta el servidor MCP de IOL (solo las tools de `mcp_tools`).
    """
    perfil = (f"Perfil: {profile.archetype}. Conocimiento {profile.conocimiento:.1f} de 3. "
              f"Temperamento {profile.temperamento:.0f} de 100 (0 = nervioso, 100 = aguanta todo).")
    messages: list[dict] = [{"role": m["role"], "content": m["content"]} for m in history[-6:]]
    messages.append({"role": "user", "content": question})
    betas = ["server-side-fallback-2026-07-01"]
    extra: dict = {}
    system = f"{CHAT_SYSTEM}\n{perfil}"
    if mcp_token and mcp_tools:
        betas.append("mcp-client-2025-11-20")
        extra["mcp_servers"] = [{"type": "url", "url": os.environ.get("IOL_MCP_URL", "https://mcp.invertironline.com"),
                                 "name": "iol", "authorization_token": mcp_token}]
        extra["tools"] = [{"type": "mcp_toolset", "mcp_server_name": "iol", "default_config": {"enabled": False},
                           "configs": {name: {"enabled": True} for name in mcp_tools}}]
        system += MCP_HINT
    system += f"\n\nCONTEXTO (datos verificados de la cuenta):\n{context}"

    used: list[str] = []
    text = ""
    try:
        client = anthropic.Anthropic(timeout=45.0, max_retries=1)
        for _ in range(4):  # si el turno se pausa por herramientas del servidor, se retoma
            response = client.beta.messages.create(
                model=MODEL, max_tokens=8000, betas=betas, fallbacks="default",
                output_config={"effort": "low"}, system=system, messages=messages, **extra)
            for block in response.content:
                if block.type == "mcp_tool_use":
                    used.append(block.name)
                    trace.add("mcp", block.name, "la eligió Claude para responder en el chat")
                if block.type in TOOL_BLOCKS:
                    text = ""  # lo que dijo antes de consultar no es la respuesta
                elif block.type == "text":
                    text += block.text
            if response.stop_reason != "pause_turn":
                break
            messages.append({"role": "assistant", "content": response.content})
    except (anthropic.APIStatusError, anthropic.APIConnectionError) as e:
        log.warning("Claude no disponible para el chat (%s)", type(e).__name__)
        if mcp_token:  # plan B: sin herramientas, con el contexto de la cuenta
            return chat(context, profile, history, question)
        return "Ahora no puedo responderte, probá de nuevo en un rato."
    if response.stop_reason == "refusal":
        return "Eso no te lo puedo responder. Si querés, preguntame por tu cuenta o por algún concepto."
    text = text.strip()
    if DISCLAIMER not in text:
        text = f"{text}\n\n{DISCLAIMER}"
    trace.add("claude", "Respondió en el chat", f"{len(used)} consulta(s) al MCP de IOL" if used else "con el contexto de la cuenta")
    if used:
        text += "\n\n🔎 Consulté en IOL (MCP): " + ", ".join(dict.fromkeys(used))
    return text
