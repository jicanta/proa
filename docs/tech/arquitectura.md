# Arquitectura del MVP

> Detalle de MCP, OAuth y REST en [iol-mcp-y-api.md](iol-mcp-y-api.md). Si algo de acá choca con ese doc, **manda el otro**: está investigado contra la documentación.

```
                 ┌──────────────── loop proactivo (cada N min / botón "⏩ demo") ───────────────┐
                 │                                                                              │
 IOL MCP  ◀──────┤  1. Fetcher: get_portfolio, get_balance, get_activities,                     │
 (OAuth,         │     get_next_corporate_events, get_price_history, get_caucion_rates...      │
 Streamable      │        │  snapshot JSON (y se cachea en disco como fixture para el plan B)   │
 HTTP)           │        ▼                                                                     │
                 │  2. Watchers (Python puro, determinístico) → Eventos {tipo, impacto_$, datos}│
                 │        ▼                                                                     │
                 │  3. Priorizador + anti-spam (máx N/día, dedupe, "Ahora no")                  │
                 │        ▼                                                                     │
                 │  4. Redactor LLM (Claude): evento + perfil/nivel → mensaje + micro-lección   │
                 │        ▼                                                                     │
                 │  5. Telegram bot → mensaje con botones inline                                │
                 └──────────────────────────────────────────────────────────────────────────────┘
                                  │ el usuario toca un botón
                                  ▼
            "Explicame más" → LLM conversacional (con acceso a tools de lectura del MCP)
            "Simular"       → validate_* / simulate_* → costos reales
            "Hacerlo"       → place_* en modo "Confirmar operaciones" → link de IOL de un solo uso
```

## Stack sugerido (lo más rápido para 3 personas en 6 h)

- **Python 3.12**: `mcp` (SDK cliente con OAuth), `anthropic`, `python-telegram-bot` (o `httpx` contra la Bot API directo), `apscheduler`, `pydantic`.
- **Estado**: un `state.json` o SQLite (perfil, nivel, conceptos vistos, eventos enviados). Nada de infra.
- **LLM**: Claude (`claude-sonnet-5-5` para redactar: rápido y barato; `claude-opus-5-5` si sobra tiempo para la conversación).
- **UI**: Telegram *es* la UI. Opcional si sobra tiempo: una página web simple con "conceptos aprendidos" y "$ rescatados de la inflación" para el cierre del pitch.

## Acceso a datos: 3 caminos (decidir a las 11:15, después de probar)

| Opción | Cómo | Pros | Contras |
|---|---|---|---|
| **A. Cliente MCP propio** | SDK `mcp` de Python con `streamablehttp_client` + OAuth (login en el browser una vez, guardar token) | Usa el MCP (lo que pide la consigna) y tenemos control total del loop | Hay que resolver OAuth/DCR. Ver hallazgos en el doc técnico |
| **B. Conector MCP de la API de Anthropic** | `mcp_servers=[{url, authorization_token}]` en Messages API | Claude llama las tools solo, poco código | Igual hace falta el token OAuth. Menos control determinístico |
| **C. REST API de IOL** | `POST /token` (password grant) + endpoints REST | Simple, sin OAuth | **No es el MCP** (pesa en la evaluación) y la API puede requerir activación previa de IOL |

**Hallazgos verificados** (detalle en [iol-mcp-y-api.md](iol-mcp-y-api.md)):
- El MCP soporta **OAuth con registro dinámico de clientes (`/register`), PKCE S256 y clientes públicos**. Un backend propio *puede* ser cliente MCP.
- La forma más rápida de conseguir un token del MCP: `npx @modelcontextprotocol/inspector` → "Quick OAuth Flow".
- REST: `POST https://api.iolinversiones.com/auth/token` (password grant, el access token dura 15 min y el refresh 30 días). No hay sandbox: **es plata real**.
- WebSocket de precios: `wss://stream-marketdata.invertironline.com` (ping cada 15 s, máx. 50 símbolos). Hoy no sirve porque el mercado está cerrado.

**Recomendación (híbrida)**:
1. **Loop de watchers**: cliente MCP propio (opción A) si el OAuth sale en menos de 45 min; si no, REST con password grant (opción C, sin browser).
2. **Cuando un watcher dispara** → Claude con el **conector MCP de IOL** (opción B, con allowlist de tools de lectura y `validate_*`) redacta y responde "Explicame más". Así **el MCP es protagonista** de la parte de IA, que es lo que pide la consigna.
3. La cuenta va en modo **"Confirmar operaciones"**: el agente solo genera el link de confirmación de IOL.
4. Si a las 13:00 algo no anda → pedir ayuda a los mentores de IOL y seguir con **fixtures** (JSON guardados) para no bloquear a nadie.
5. **Probar el login REST con la cuenta real antes de las 12:00**: no está documentado cómo se lleva con el 2FA.

## Estructura de repo sugerida

```
app/
  iol_client.py      # conexión MCP + llamadas a tools + cache a fixtures/
  watchers/          # un archivo por watcher: idle_cash.py, corporate_events.py, drawdown.py, concentration.py
  engine.py          # loop: fetch → watchers → priorizar → redactar → enviar
  writer.py          # prompts del LLM (nivel 0-3, tono criollo, disclaimer)
  bot.py             # Telegram: envío + callbacks de botones
  profile.py         # onboarding de 3 preguntas, nivel, conceptos vistos
  demo.py            # "⏩ avanzar el tiempo": inyecta escenarios (caída, dividendo) sobre datos reales
fixtures/            # snapshots reales del MCP (plan B offline)
```

## Reparto técnico (3 personas)

- **P1: Integración IOL**: OAuth + `iol_client.py` + guardar fixtures. Después: flujo `validate_*` → `place_*`.
- **P2: Cerebro**: watchers + priorizador + `writer.py` (prompts por nivel). Trabaja contra fixtures desde el minuto 1.
- **P3: Producto y demo**: bot de Telegram + botones + onboarding + `demo.py` + pitch/slides/video.

Contrato entre P1 y P2 desde el inicio: **el formato del snapshot JSON**. Así nadie se bloquea.

## Prompt base del redactor (borrador)

```
Sos {nombre}, un asistente de inversiones de IOL para personas que recién empiezan.
Hablás en español rioplatense, claro, cálido y breve (máx 6 líneas).
Nivel del usuario: {nivel} (0 = nunca invirtió, 3 = conoce instrumentos).
Conceptos que ya conoce: {conceptos}.
Evento detectado (datos verificados, NO inventes números): {evento_json}
Estructura: 1) qué pasó con números de su cuenta, 2) por qué le importa,
3) un concepto nuevo en 1-2 líneas (solo si no lo conoce), 4) opciones, sin recomendar un activo puntual.
Nunca prometas rendimientos. Si falta un dato, decilo. Cerrá con: "Info educativa, no es asesoramiento."
```
