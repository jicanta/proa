# ⛵ Proa: el agente de IOL que te habla primero

> HackaIOL 2026 (Computer Society ITBA + IOL Inversiones).

Los asistentes de inversión son **reactivos**: esperan a que preguntes. Pero el que recién empieza no sabe qué preguntar, y el que ya invierte deja de mirar la cuenta cuando el mercado no le llama la atención. En Argentina hay 24,6 millones de cuentas comitentes y, en un mes promedio, opera menos de 1 de cada 20 (BYMA, mayo 2026).

**Proa es proactivo.** Mira tu cuenta de IOL, detecta lo que importa y te escribe por Telegram con tus números, a tu nivel y con opciones que podés ejecutar con un toque. Su objetivo es **reducir los baches de inactividad**.

## Probalo en 5 minutos, sin instalar nada

Proa está deployado en Railway, conectado a la cuenta del equipo en el **simulador de IOL** (no hay plata real). Necesitás Telegram y un navegador.

| | |
|---|---|
| **Bot** | [@Varela32bot](https://t.me/Varela32bot) |
| **Panel** | https://proa-production-62377e06.up.railway.app · usuario `proa` · contraseña `Varela32$` |
| **Estado del servicio** | https://proa-production-62377e06.up.railway.app/health |

Proa escribe cuando pasa algo en la cuenta. Como un sábado no pasa nada, el **panel** hace de máquina del tiempo: adelanta o retrocede la fecha que ve Proa y corre las mismas reglas de siempre. No inventa precios ni eventos.

### 1. Conectate (1 minuto)

1. En Telegram, abrí [@Varela32bot](https://t.me/Varela32bot) y mandá `/start`.
2. Tocá **Acepto y empiezo** y respondé las 4 preguntas.
3. Proa te muestra el perfil que armó. Tocá **Sí, soy así** (o corregilo).
4. Abrí el panel. Arriba a la derecha, las etiquetas tienen que estar en verde: API de IOL, MCP de IOL · 42 tools, Claude y chat conectado.

### 2. El recorrido

Dejá el panel y el chat a la vista. En el panel elegís **quién es el usuario** y **qué pasa**; el aviso llega al chat. La columna "Actividad en vivo" muestra cada llamada a IOL, cada regla y cada texto de Claude validado.

| # | En el panel | Qué llega al chat | Qué muestra |
|---|---|---|---|
| 1 | **Cuenta real del simulador** → elegí *18/12/2026 · aguinaldo* → **⏩ Fecha de calendario** | Un aviso por el aguinaldo, con el saldo y la tasa de caución de hoy | Proa escribe primero, con un motivo real y los números de la cuenta |
| 2 | **Cuenta real** → **⏩ Pasan 5 días con la plata quieta** | El aviso de plata parada: cuánto pierde contra la inflación y qué pagan hoy Mercado Pago, Ualá, Balanz y Cocos | En el chat: *Simular* (costos reales) → *Hacerlo* → *25%* → *✅ Confirmar*. La caución se coloca en el simulador y nada se ejecuta sin confirmar |
| 3 | **Tomi ⚡** → **⏩ Pasa un mes sin operar** | "Hace 31 días que no operás…", con lo que pasó en su cartera | Reactivar al que venía operando y dejó: el problema central |
| 4 | **Sofi 💎** → **⏩ Pasa un mes sin operar** | Nada. El panel explica que para ella no es un bache | La regla decide cuándo *no* escribir |
| 5 | **Tomi ⚡** → elegí una caída → **⏩ Caída real de GOOGL**. Después **Sofi 💎** → la misma caída | Dos mensajes distintos con los mismos botones | Mismo evento, distinto mensaje según el perfil. Las opciones no cambian: Proa informa, no recomienda |
| 6 | **Sofi 💎** → **⏩ Suba fuerte** | El aviso de ganancia. Probá *Rotar una parte* → un destino → *10%* → *✅ Confirmar* | Vende GOOGL y compra el destino en el simulador |
| 7 | Nada: escribile al bot "¿Qué fondos de dinero hay en IOL y cuánto paga la caución a 7 días?" | La respuesta, con datos del momento | En el panel aparecen en violeta las tools del MCP de IOL que eligió Claude |

Otras cosas para probar:

- **Proteger (stop loss)** en el aviso de caída: crea un stop loss real por el MCP de IOL.
- **Ahora no**: pregunta el motivo y, según la respuesta, silencia ese aviso por un tiempo.
- **Explicame más** en cualquier aviso, o cualquier pregunta suelta.
- Disparar dos veces el mismo aviso sin cambiar de usuario: el concepto se explica solo la primera vez.
- `/perfil` muestra cómo te ve Proa. `/revisar` revisa la cuenta en el momento.
- En el panel, la tarjeta **Perfil** cambia con cada respuesta, y **Reiniciar la demo** deja los contadores en cero.

### Qué es real y qué es de ejemplo

- **La cuenta, los saldos, los precios, las tasas, los costos y las operaciones son reales del simulador de IOL.**
- La cuenta del simulador arranca vacía, sin historial. Para mostrar la personalización hay **dos personas demo** (Sofi y Tomi) con un historial de ejemplo de compras y ventas de GOOGL. Sus precios y las caídas son los reales del historial de IOL; lo único de ejemplo es qué hicieron ellos en cada caída.
- Los botones ⏩ adelantan o retroceden la fecha que ve Proa. No se inventa ningún precio: las caídas son las que tuvo GOOGL y las fechas del calendario son reales.

### Tené en cuenta

- **Proa atiende un solo chat: el último que mandó `/start`.** Si otra persona lo manda mientras probás, los avisos pasan a llegarle a ella. Volvé a mandar `/start` para recuperarlo.
- **Sofi y Tomi no son otros usuarios de Telegram.** Son dos historiales de ejemplo que se aplican sobre la cuenta. Al elegirlos en el panel, sus avisos llegan al mismo chat conectado: el tuyo.
- Los botones de un chat que ya no está conectado no hacen nada.
- `/start` reinicia el onboarding y vuelve a "Cuenta real del simulador".
- **🔒 Fijar o liberar el chat** (en el panel) deja fijo el chat conectado: otro `/start` no lo cambia hasta que lo liberes. Sirve para una demo en vivo.
- Los botones del panel funcionan a cualquier hora. El loop automático (revisa la cuenta cada 5 minutos) respeta el silencio de 21 a 9.
- Las operaciones que confirmes quedan en la cuenta del simulador del equipo.

## Guía rápida para evaluar

| Criterio | Dónde mirarlo |
|---|---|
| Problema real e idea nueva | El comienzo de este README · [docs/ideas/idea-principal.md](docs/ideas/idea-principal.md) · [docs/research/](docs/research/) |
| Uso de las tools de IOL | [Cómo usa IOL](#cómo-usa-iol): servidor MCP (`app/iol_mcp.py`, el chat en `app/writer.py`, el stop loss en `app/bot.py`) y API REST (`app/iol_rest.py`, `app/actions.py`) |
| Que funcione y sea simple | [El recorrido](#2-el-recorrido) sobre el deploy · sin credenciales: `uv run pytest` y `uv run python scripts/demo_offline.py` |
| Deployado | [`/health`](https://proa-production-62377e06.up.railway.app/health) muestra la versión y el autochequeo · [DEPLOY.md](DEPLOY.md) |

Si evaluás con un agente de código: [AGENTS.md](AGENTS.md) empieza con qué correr, dónde está cada cosa y qué llamadas del panel tienen efectos (mandan mensajes reales).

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

## Correrlo en tu máquina

### Sin ninguna credencial ni red

```bash
git clone https://github.com/jicanta/proa.git && cd proa
uv sync                                  # sin uv: pip install uv
uv run pytest                            # 62 tests: watchers, perfil, redactor, validación y flujos del bot
uv run python scripts/demo_offline.py    # el recorrido completo, impreso en la terminal
```

Solo necesitás [uv](https://docs.astral.sh/uv/) (instala Python 3.12 por su cuenta).

`demo_offline.py` corre el bot de verdad (mismas reglas, perfil y flujos) con IOL y Telegram simulados en memoria, y muestra lo que vería el usuario: el onboarding, cada aviso con sus botones, una caución confirmada y la misma caída contada distinto a Sofi y a Tomi. Los datos son de una cuenta ficticia de prueba y los textos son las plantillas, sin la redacción de Claude.

### Con tu propia cuenta

| Qué | ¿Obligatorio? | De dónde sale |
|---|---|---|
| Cuenta de IOL habilitada en el simulador | Sí | `IOL_USERNAME` y `IOL_PASSWORD` |
| Bot de Telegram propio | Sí | [@BotFather](https://t.me/BotFather) → `/newbot` (1 minuto). No uses el token de @Varela32bot: Telegram entrega los mensajes a un solo proceso por bot |
| API key de Anthropic | Recomendado | Sin ella los avisos salen con la plantilla (sin la redacción de Claude) y el chat libre no responde |
| Autorización del MCP de IOL | Opcional | `uv run python scripts/mcp_login.py` abre el navegador para entrar con la cuenta de IOL. Sin ella, el chat no consulta las tools en vivo y *Proteger* usa un piso de precio que vigila Proa |

```bash
cp .env.example .env        # completá las variables de arriba
uv sync
uv run uvicorn app.web:app --port 8000
```

Después es igual que con el deploy: `/start` a **tu** bot, abrí http://localhost:8000 (sin contraseña, salvo que definas `PANEL_PASSWORD`) y seguí [el recorrido](#2-el-recorrido).

- Con `PROA_TRADING=simulador` (así viene en `.env.example`), *✅ Confirmar* ejecuta en el simulador. Vacío: Proa avisa y simula, pero no opera.
- Para que *Vender una parte* y *Rotar una parte* se ejecuten, la cuenta tiene que tener GOOGL: `PROA_TRADING=simulador uv run python scripts/setup_demo_account.py` lo compra una vez.
- La caución mínima en IOL es de $100.000: con menos saldo, *Hacerlo* no puede colocarla.

### Pruebas de punta a punta

```bash
uv run pytest                                                         # 62 tests, sin red
PROA_TRADING=simulador uv run python scripts/e2e_live.py --sin-operar  # punta a punta contra IOL, Claude y el MCP reales
PROA_TRADING=simulador uv run python scripts/e2e_live.py               # ídem, y además ejecuta en el simulador
```

La prueba de punta a punta recorre los flujos como un usuario (onboarding, los tres avisos, chat, panel) y verifica contra IOL que cada operación quedó registrada. Necesita el `.env` completo. Captura los mensajes en memoria en vez de usar el bot, así no interfiere con un deploy en marcha.

## Deploy

Es un solo proceso (panel web, bot de Telegram y loop proactivo) definido en el `Dockerfile`. El paso a paso para subirlo a Railway, verificarlo y resolver problemas está en **[DEPLOY.md](DEPLOY.md)**.

## Variables de entorno

| Variable | Para qué |
|---|---|
| `IOL_USERNAME`, `IOL_PASSWORD` | **Obligatorias.** Cuenta de IOL (simulador) |
| `ANTHROPIC_API_KEY` | Redactor y chat. Sin ella, Proa manda las plantillas |
| `TELEGRAM_BOT_TOKEN` | **Obligatoria.** Bot de Telegram |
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
tests/             62 tests
scripts/           recorrido sin credenciales (demo_offline.py), prueba de punta a punta (e2e_live.py), pruebas de conexión con IOL
docs/              investigación, bases del evento y pitch
AGENTS.md          especificación completa y registro de decisiones
```

## Lo que sigue (roadmap)

Concentración por activo, sector y moneda · dólares según su origen y colchón de ahorro · umbral de inactividad ajustado al ritmo propio de cada usuario · noticias con fuente · recompra con plan definido por el usuario · fondos comunes como destino de la plata parada (vía MCP) · WhatsApp.

---

Proa da información educativa y no constituye asesoramiento financiero.
