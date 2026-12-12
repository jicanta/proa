# ⛵ Proa: el agente de IOL que te habla primero

> HackaIOL 2026 (Computer Society ITBA + IOL Inversiones).

Los asistentes de inversión son **reactivos**: esperan a que preguntes. Pero el que recién empieza no sabe qué preguntar, y el que ya invierte deja de mirar la cuenta cuando el mercado no le llama la atención. En Argentina hay 24,6 millones de cuentas comitentes y, en un mes promedio, opera menos de 1 de cada 20 (BYMA, mayo 2026).

**Proa es proactivo.** Mira tu cuenta de IOL, detecta lo que importa y te escribe por Telegram con tus números, a tu nivel y con opciones que podés ejecutar con un toque. Su objetivo es **reducir los baches de inactividad**.

## Está online

- **Bot:** [@Varela32bot](https://t.me/Varela32bot) en Telegram. Mandale `/start`.
- **Panel de operador:** https://proa-production-62377e06.up.railway.app (pide usuario `proa` y la contraseña del equipo).
- **Estado del servicio:** https://proa-production-62377e06.up.railway.app/health

Corre en Railway, contra la cuenta del equipo en el simulador de IOL.

## Qué hace

| Aviso | Cuándo dispara | Qué te ofrece |
|---|---|---|
| 💸 **Plata parada** | Saldo sin invertir mayor a `max(2% de la cuenta, $15.000)` durante 3 días hábiles | Compara contra la inflación y contra lo que pagan hoy los fondos de dinero de Mercado Pago, Ualá, Balanz y Cocos · simular una caución con costos reales · colocarla · "Ahora no" con motivo |
| 📉 **Antipánico** | Una posición cae fuerte en 1 a 5 días. El umbral depende de tu temperamento (−5% si sos nervioso, −15% si aguantás) y de la volatilidad del activo | Mantener · proteger con un stop loss real · comprar más · vender una parte |
| 📅 **Calendario** | En los días previos a una fecha que importa: aguinaldo (30/6 y 18/12), cierre de trimestre, elecciones, resultados de una empresa que tenés (fecha estimada de Nasdaq) o un cobro de dividendos o bonos (MCP de IOL) | Según la fecha: simular y colocar una caución · proteger con un stop loss · no hacer nada |
| 👋 **Usuario inactivo** | Alguien que venía operando seguido (3 o más operaciones en 6 meses) lleva 30 días sin operar. Al que nunca operó seguido no le avisa | Le cuenta qué pasó con su cartera mientras no miraba · simular o colocar una caución con la plata quieta · no hacer nada |
| 🚀 **Anti-euforia** | Una posición gana 15% o más desde tu compra | Asegurar la ganancia con un stop loss · rotar una parte (lista general de categorías, con activos de ejemplo) · pasar a efectivo |

Además:

- **Perfil que se calcula solo.** Cinco dimensiones (riesgo, temperamento, conocimiento, liquidez, rotación) salen del onboarding y, sobre todo, de tu historial: lo que hacés pesa 70% y lo que decís, 30%. Se resumen en un arquetipo visible y corregible (💎 Holder de acero, ⚡ Trader inquieto, 🐢 Ahorrista cauto, 🎯 Estratega, 🧭 Explorador) y cambian con cada respuesta.
- **El mismo evento, distinto mensaje.** El perfil cambia cuándo te avisa (al nervioso, una caída de 5%; al que aguanta, recién una de 15%), el tono y qué parte de tu historia te recuerda. Las opciones son las mismas para todos.
- **Informa, no recomienda.** La CNV define el asesoramiento como una recomendación personalizada. Por eso Proa no elige activos según tu perfil: las listas son generales, con activos solo de ejemplo. El detalle y las fuentes están en [docs/research/cumplimiento.md](docs/research/cumplimiento.md).
- **"Explicame más".** Un chat con Claude que conoce tu cuenta y **consulta en vivo las tools del MCP de IOL** (cotizaciones, tasas, fondos, curvas, eventos corporativos). Solo tiene habilitadas las de lectura.
- **Glosario vivo.** Cada aviso enseña un concepto la primera vez y no lo repite.

## Cómo está hecho

```
API de IOL ──▶ Snapshot ──▶ Watchers ──▶ Motor ──▶ Redactor ──▶ Telegram
(simulador)   (contrato)   (código)    (prioridad)  (Claude)    (botones)
                                                                    │
              estimar ◀── elegir monto ◀── tocar un botón ◀─────────┘
                 └──▶ confirmar ──▶ ejecutar en el simulador de IOL
```

Tres decisiones de diseño:

1. **El código detecta y calcula; Claude redacta.** Los watchers son reglas determinísticas con tests. Claude no decide cuándo escribirte ni calcula ningún número.
2. **Cada texto de Claude se valida antes de enviarse.** Si aparece un número que no está en los datos, un activo fuera del universo curado, lenguaje de recomendación ("te conviene", "deberías", "lo mejor es") o falta el aviso legal, el mensaje se descarta y se envía la plantilla (`app/writer.py`, función `validate`).
3. **Nada se ejecuta sin confirmación.** Toda operación pasa por estimar costos → mostrar el resumen → "✅ Confirmar".
4. **Consentimiento al empezar.** Antes del onboarding, Proa muestra qué es, qué no es y con qué servicios de terceros procesa los datos, y registra la aceptación.

### Cómo usa IOL

Proa entra por las dos puertas de IOL:

- **Servidor MCP** (`mcp.invertironline.com`, OAuth): en el chat, Claude elige y llama las tools de lectura (`get_asset_quote`, `get_caucion_rate`, `get_fci_funds`, `get_yield_curves`, `get_next_corporate_events`, etc.). "Proteger" crea el stop loss con `create_stop_loss_or_take_profit`, que solo existe en el MCP.
- **API REST** (`api.iolinversiones.com`): el motor que vigila la cuenta, estima costos y ejecuta órdenes y cauciones.

Un único dato viene de afuera de IOL: las **tasas de referencia** de otras cuentas. Se calculan con los dos últimos valores de cuotaparte que cada fondo informa a CAFCI, tomados de la API pública de [ArgentinaDatos](https://argentinadatos.com) (`app/benchmarks.py`). Si esa fuente no responde, el aviso sale sin la comparación.

Endpoints REST:

| Para qué | Endpoint |
|---|---|
| Saldos, posiciones, movimientos y órdenes | `GET /broker/accounts/AR/balances` · `/positions` · `/activities` · `/activities/operations` |
| Precios e historial (3 años, para caídas reales y volatilidad) | `GET /broker/market-data/{símbolo}/quote` · `/bars` |
| Tasa de caución del día | `GET /broker/market-data/repos/quotes` |
| Dólar MEP implícito | `quote` de AL30 y AL30D |
| Costos sin operar | `POST /broker/repos/estimate` · `POST /broker/orders/estimate` |
| Ejecutar (con confirmación) | `POST /broker/repos` · `POST /broker/orders` |

## Probarlo

Necesitás [uv](https://docs.astral.sh/uv/), una cuenta de IOL habilitada en el simulador, una API key de Anthropic y un bot de Telegram (se crea en 1 minuto con @BotFather → `/newbot`).

```bash
cp .env.example .env        # completá IOL_USERNAME, IOL_PASSWORD, ANTHROPIC_API_KEY y TELEGRAM_BOT_TOKEN
uv sync
uv run uvicorn app.web:app --port 8000
```

1. En Telegram, abrí tu bot y mandale `/start`. Aceptá el aviso inicial y respondé las 4 preguntas.
2. Abrí el panel en http://localhost:8000. A la derecha se ve en vivo cada llamada a la API de IOL, al MCP y a Claude.
3. En el panel:
   - **"⏩ Pasan 5 días con la plata quieta"** → llega el aviso de plata parada. Probá *Simular* y *Hacerlo*.
   - Elegí **Sofi 💎** o **Tomi ⚡** y tocá **"⏩ Caída real de GOOGL"** → cada uno recibe un mensaje distinto, con las mismas opciones.
   - Con **Sofi 💎**, tocá **"⏩ Suba fuerte"** → *Rotar una parte* vende GOOGL y compra el destino elegido.
4. Escribile cualquier pregunta al bot ("¿qué es una caución?").

Para que *Vender* y *Rotar* se ejecuten, la cuenta del simulador tiene que tener GOOGL: `uv run python scripts/setup_demo_account.py` lo compra una vez.

Otros comandos del bot: `/perfil` y `/revisar` (revisa la cuenta en el momento).

### Sobre los datos de la demo

- **La cuenta, los saldos, los precios, las tasas, los costos y las operaciones son reales del simulador de IOL.**
- La cuenta del simulador arranca vacía, sin historial. Para mostrar la personalización hay **dos personas demo** (Sofi y Tomi) con un historial de ejemplo de compras y ventas de GOOGL. Sus precios y las caídas son los reales del historial de IOL; lo único de ejemplo es qué hicieron ellos en cada caída.
- "Pasan 5 días" y "Caída real" adelantan o retroceden la fecha que ve Proa. No se inventa ningún precio.

### Tests

```bash
uv run pytest                                                         # 57 tests, sin red: watchers, perfil, redactor y flujos del bot
PROA_TRADING=simulador uv run python scripts/e2e_live.py --sin-operar  # punta a punta contra IOL, Claude y el MCP reales
PROA_TRADING=simulador uv run python scripts/e2e_live.py               # ídem, y además ejecuta en el simulador
```

La prueba de punta a punta recorre los flujos como un usuario (onboarding, los tres avisos, chat, panel) y verifica contra IOL que cada operación quedó registrada. Captura los mensajes en memoria en vez de usar el bot, así no interfiere con un deploy en marcha.

## Deploy

Es un solo proceso (panel web, bot de Telegram y loop proactivo) definido en el `Dockerfile`. El paso a paso para subirlo a Railway, verificarlo y resolver problemas está en **[DEPLOY.md](DEPLOY.md)**.

## Variables de entorno

| Variable | Para qué |
|---|---|
| `IOL_USERNAME`, `IOL_PASSWORD` | Cuenta de IOL (simulador) |
| `ANTHROPIC_API_KEY` | Redactor y chat. Sin ella, Proa manda las plantillas |
| `TELEGRAM_BOT_TOKEN` | Bot de Telegram |
| `PROA_TRADING` | `simulador` habilita la ejecución de operaciones. Vacío: solo avisa y simula |
| `PANEL_PASSWORD` | Si está, el panel pide usuario `proa` y esta contraseña |
| `STATE_PATH` | Dónde se guarda el estado (por defecto `state.json`) |
| `PROA_MODEL` | Modelo de Claude (por defecto `claude-opus-5-5`) |
| `PROA_BENCHMARKS` | `off` quita la comparación con otras cuentas |
| `MCP_AUTH_PATH`, `IOL_MCP_AUTH_JSON` | Autorización del MCP de IOL (la genera `scripts/mcp_login.py`) |

⚠️ Proa opera solo por la API, que durante la hackathon apunta al simulador. **La web de IOL opera con dinero real.**

## Estructura

```
app/
  snapshot.py      contrato: la foto de la cuenta que consumen todos
  iol_rest.py      cliente de la API de IOL · iol_client.py: respuestas de IOL → Snapshot
  iol_mcp.py       cliente del servidor MCP de IOL (OAuth, tools, renovación de token)
  watchers/        idle_cash.py · drawdown.py · rally.py · calendar.py · inactivity.py
  calendar_events.py  fechas: aguinaldo, trimestre, elecciones, resultados (Nasdaq) y cobros (MCP de IOL)
  market.py        caídas, recuperaciones y volatilidad sobre el historial
  profile.py       dimensiones, arquetipos y "ya te conozco"
  universe.py      universo curado de activos y destinos de rotación
  benchmarks.py    tasas de referencia de otras cuentas (CAFCI)
  engine.py        prioridad (urgencia × impacto en $) y presupuesto de avisos
  writer.py        plantillas, Claude y validación
  actions.py       estimar y ejecutar en el simulador
  bot.py           flujos de Telegram · channels/telegram.py
  personas.py      personas demo sobre precios reales
  web.py           panel en vivo (controles, perfil, impacto y actividad) y arranque
  trace.py         traza de lo que hace Proa por dentro, para el panel
tests/             57 tests
scripts/           prueba de punta a punta (e2e_live.py), pruebas de conexión con IOL y preparación de la cuenta
docs/              investigación, bases del evento y pitch
AGENTS.md          especificación completa y registro de decisiones
```

## Lo que sigue (roadmap)

Concentración por activo, sector y moneda · dólares según su origen y colchón de ahorro · umbral de inactividad ajustado al ritmo propio de cada usuario · noticias con fuente · recompra con plan definido por el usuario · fondos comunes como destino de la plata parada (vía MCP) · WhatsApp.

---

Proa da información educativa y no constituye asesoramiento financiero.
