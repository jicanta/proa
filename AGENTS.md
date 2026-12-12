# AGENTS.md: especificación del proyecto

> Fuente de verdad para cualquier agente de código (Claude Code, Codex, Cursor, etc.) y para el equipo.
> `CLAUDE.md` importa este archivo. Si cambia una decisión, **se actualiza acá primero**.
> Última actualización: 2026-12-12 17:10 (entregado). **Empezá por §0**; el estado final está en §13.

## 0. Empezá por acá (personas y agentes)

**Qué es.** Proa es un agente proactivo sobre IOL: mira la cuenta, detecta con reglas en código y le escribe primero al usuario por Telegram, con opciones que se confirman con un toque. `README.md` explica cómo probarlo; este archivo es la especificación y la bitácora del día.

**Verificarlo sin credenciales ni red (1 minuto):**

```bash
uv sync                                   # sin uv: pip install uv
uv run pytest                             # 62 tests
uv run python scripts/demo_offline.py     # el bot de verdad con IOL y Telegram simulados: imprime cada aviso con sus botones
```

**Verificar el deploy sin efectos secundarios:**

- `GET https://proa-production-62377e06.up.railway.app/health` (público): versión deployada y autochequeo (API de IOL, cantidad de tools del MCP, bot, key de Claude, ejecución en simulador, volumen).
- `GET /` y `GET /api/state`, con usuario `proa` y la contraseña que figura en el `README.md`: panel, perfil y traza en vivo. Son de solo lectura.
- ⚠️ Los `POST` del panel (`/scenario`, `/persona`, `/tick`, `/reset`, `/lock`) **mandan mensajes reales de Telegram al chat conectado o cambian el estado de la demo**. Son para una persona con el chat abierto: un agente no debería llamarlos por su cuenta.

**Dónde mirar cada criterio de evaluación (§1):**

| Criterio | Dónde está |
|---|---|
| Uso de las tools de IOL | **MCP**: `app/iol_mcp.py` (OAuth, renovación del token, listas `MARKET_TOOLS` y `ACCOUNT_TOOLS`) · `app/writer.py`, función `chat` (Claude elige y llama las tools de lectura con el conector MCP) · `app/bot.py` (`create_stop_loss_or_take_profit` al confirmar "Proteger") · `app/calendar_events.py` (`get_next_corporate_events`). **API REST**: `app/iol_rest.py`, `app/iol_client.py` y `app/actions.py` (estimar y ejecutar) |
| Que funcione y sea simple | `uv run pytest` · `scripts/demo_offline.py` · `scripts/e2e_live.py` (contra IOL, Claude y el MCP reales; necesita credenciales) · un solo proceso (`Dockerfile`) |
| Deployado | `/health` · `DEPLOY.md` |
| Problema real e idea nueva | `README.md` · `docs/ideas/idea-principal.md` · `docs/research/` |

**Qué está construido** (detalle en §13): avisos de plata parada, caída (antipánico), suba (anti-euforia), calendario y usuario inactivo · perfil con 5 dimensiones y arquetipo · redactor con Claude, validado en código · chat con las tools de lectura del MCP · ejecución en el simulador con confirmación (caución, compra y venta por REST; stop loss por MCP) · panel web.

**No construido (roadmap):** concentración · dólares por origen · bache relativo al ritmo de cada usuario · noticias con búsqueda web · recompra · resumen semanal · fondos comunes como destino · WhatsApp.

**Cómo leer el resto.** Las secciones 1 a 12 son la especificación y el plan tal como se escribieron durante el día: describen también lo que quedó como roadmap y decisiones que después cambiaron. Si algo de esas secciones contradice al `README.md`, al registro de decisiones (§10 y las filas con hora que siguen a §11 y §12) o a §13, valen estos últimos.

## 1. Contexto

- **Evento**: HackaIOL (Computer Society ITBA + IOL Inversiones). Sábado 12/12/2026, 11 a 19 h. Equipo de 3.
- **Consigna**: construir algo con IA sobre el **MCP de IOL** (`https://mcp.invertironline.com`).
- **Simulador**: el equipo tiene **una cuenta en el simulador de IOL** con saldo inicial (igual para todos los equipos). **El MCP y la API van contra el simulador**: se puede operar sin riesgo. ⚠️ **La web de IOL es dinero real: nunca operar ahí.**
- La cuenta del simulador **arranca vacía**: no hay historial ni posiciones. El historial y las posiciones de la demo salen de **personas demo** (§12).
- **Evaluación**: 40% problema real + idea nueva · 20% uso de las tools de IOL · 20% que funcione y sea simple · **20% deployado**. Entrega: deployado o, si no, instrucciones claras para correrlo.
- **Horarios**: code freeze **17:00**, demos **17:30**.
- Hoy es sábado: el mercado real está cerrado. Hay que confirmar si el simulador mueve precios.
- La investigación previa está en [`docs/`](docs/). Arrancar por [`docs/ideas/idea-principal.md`](docs/ideas/idea-principal.md) y [`docs/tech/iol-mcp-y-api.md`](docs/tech/iol-mcp-y-api.md).

## 2. Producto

**Estado: entregado.** Esta sección es la especificación de producto tal como se definió; qué se construyó está en §0 y §13. Lo marcado ✅ se decidió; lo marcado ❓ quedó abierto.

| | Tema | Valor |
|---|---|---|
| ✅ | Nombre | **Proa** (proactivo; la proa va adelante) |
| ✅ | Concepto | **Agente proactivo**: mira la cuenta de IOL y **te escribe primero** cuando pasa algo que importa |
| ✅ | Objetivo | **Reactivar** a los inactivos, **mantener** a los activos y que **operen más**, siempre con operaciones justificadas por su propia cuenta |
| ✅ | Usuario | Usuario de IOL **inactivo o en riesgo de estarlo**, y el activo al que se quiere mantener. El principiante (cuenta fondeada, no sabe qué preguntar) es el caso más común, no el único |
| ✅ | Canal | **Core independiente del canal** (interfaz `Channel`). Se desarrolla con **Telegram**; en paralelo se prueba **WhatsApp (Meta Cloud API)** con límite hasta las **13:30**. Si anda, la demo va por WhatsApp |
| ✅ | Watchers | **Nivel 1 (obligatorio)**: plata parada, concentración, antipánico. **Nivel 2 (si hay tiempo)**: cobro que viene, resumen semanal. Ver §2.1 |
| ✅ | Héroe de la demo | **Plata parada**: aviso → Explicame más → Simular (`validate_caucion` / `validate_fci_subscription`) → link de confirmación de IOL |
| ✅ | Personalización | **Onboarding** (horizonte, tolerancia a perder 20%, conocimiento, **qué hacer con el efectivo: dejarlo parado o en un FCI money market**) → perfil + nivel 0 a 3 + **glosario vivo** (cada concepto visto se marca y no se repite) |
| ✅ | Modo demo | **Panel web de operador** (local) con botones que disparan escenarios. En el chat no aparece nada raro |
| ✅ | Web de impacto | Segunda vista de la misma app: conceptos aprendidos y $ rescatados de la inflación, para el cierre del pitch |
| ✅ | LLM | API key de Anthropic **personal de un integrante** (va en `.env`, nunca en el repo) |
| ✅ | Deploy | **Railway**: un servicio Python persistente (bot de Telegram con long polling + FastAPI) y un volumen para el estado |

| ✅ | "Explicame más" | **Chat abierto** con Claude y las tools de lectura del MCP (allowlist) |
| ✅ | Cuenta de la demo | Cuenta real con **pesos sin invertir** → la plata parada se muestra con números reales |
| ✅ | "Hacerlo" en la demo | **Se confirma en vivo** una caución chica (~$10.000) desde el link de IOL, y la confirma un humano. ⚠️ Hoy es sábado: **probar antes** si IOL acepta cauciones o las encola fuera de horario. Si no, plan B: mostrar el link sin confirmar |

### 2.1 Watchers

| Nivel | Watcher | Datos reales hoy | Tools MCP principales |
|---|---|---|---|
| 1 | Plata parada 💸 | ✅ Sí | `get_balance`, `get_caucion_rates`, `get_fci_funds`, `validate_caucion`, `validate_fci_subscription` |
| 1 | Concentración 🥚 | ✅ Sí | `get_portfolio`, `get_asset_info` |
| 1 | Antipánico 📉 | ⚠️ La caída se inyecta con el modo demo; la historia es real | `get_portfolio`, `get_price_history`, `get_asset_quote` |
| 2 | Cobro que viene 📅 | Depende de la cartera | `get_next_corporate_events`, `get_fixed_income_analytics` |
| 2 | Resumen semanal 🗞️ | ✅ Sí | `get_portfolio`, `get_activities`, `get_price_history` |

### 2.2 Restricciones del canal WhatsApp (si se usa)
- Máximo **3 botones** de respuesta: `Explicame más` · `Simular` · `Hacerlo`. "Ahora no" va como texto o lista.
- Ventana de **24 h**: en la demo, el celular le manda "hola" al número antes de empezar. En producción harían falta plantillas aprobadas por Meta (mencionarlo en el pitch como camino a escala).
- Los callbacks entran por webhook público (túnel con cloudflared o ngrok).
- Nada de bibliotecas no oficiales (whatsapp-web.js, Baileys): violan los términos de WhatsApp.

### 2.3 Watcher: plata parada ✅

**Disparo en ARS** (no cuenta el efectivo *reservado* por una toma de ganancia, §2.6)
- `umbral = max(2% del valor total de la cuenta, $15.000)`
- **Aviso principal**: saldo disponible en ARS ≥ `umbral` y quieto ≥ **3 días hábiles** → "tenés $X parados perdiendo contra la inflación".
- **Aviso suave**: saldo disponible en ARS entre **$1.000** y `umbral`, quieto **7 días** → "no estás aprovechando el 100% de tu plata".

**Disparo en USD** (con `get_activities`)
- Monto parado en USD = suma de **ingresos internos de IOL en USD** (vencimiento de caución, dividendos, renta o amortización de bonos, venta de activos) **desde la última inversión en USD**, con el saldo USD disponible como tope.
- Los USD que entraron como **ahorro** (depósito externo) no se tocan.
- ⚠️ Hay que verificar con un `get_activities` real que se pueda distinguir el origen de cada movimiento.
- 💡 Idea a futuro: **colchón de ahorro en USD** configurable (por ejemplo, 10k USD en efectivo o en un FCI money market en dólares). Todo lo que supere el colchón se considera invertible.

**Contenido**: qué pasó (monto, días), cuánto pierde (lo calcula el código con la inflación mensual del INDEC; en USD se habla de costo de oportunidad, no de pérdida) y opciones para ponerla a rendir, con las tasas reales del día.

**Opciones ofrecidas**: **personalizadas** según el onboarding, la cartera actual y las decisiones previas del usuario ante notificaciones (§2.4). Se personaliza el *tipo* de instrumento y el orden; nunca se recomienda un activo puntual.

**Acciones y lo que pasa después**
- `Explicame más` → chat abierto con el MCP, al nivel del usuario.
- `Simular` → compara las opciones para el saldo parado con `validate_*` (costos e impuestos reales).
- `Hacerlo` → **el usuario elige el monto** (25% · 50% · Todo · escribir un monto) → `validate_*` → link de confirmación de IOL.
- `Ahora no` → pregunta el motivo:
  - "La voy a usar pronto" → no vuelve a avisar sobre ese saldo; reaparece solo si sigue quieto 7 días más.
  - "No me interesa invertirla" → se marca como ahorro elegido; no se avisa más sobre ese saldo y la personalización lo registra.
  - "Avisame más tarde" → re-aviso en 3 días hábiles.
- **Si lo ignora**: un re-aviso a los 7 días. Después, ese saldo solo aparece en el resumen semanal.
- Cada respuesta alimenta la personalización (§2.4).

### 2.5 Watcher: concentración (en definición)

**Qué mide** (tres ejes)
- **Por activo**: una acción, bono u ON que pesa demasiado. Los FCI y CEDEARs de ETFs (SPY, QQQ, etc.) **no cuentan**, porque ya están diversificados adentro.
- **Por sector**: por ejemplo, "70% en bancos argentinos" aunque sean 3 acciones distintas. Sale de `get_asset_info` (⚠️ verificar que devuelva el sector).
- **Por país o moneda**: por ejemplo, "100% riesgo Argentina". Los CEDEARs son exposición al exterior aunque coticen en pesos.

**Umbral dinámico**: la base sale del **perfil** del onboarding (referencia: conservador 25%, moderado 40%, agresivo 60% por activo) y se ajusta según el **historial de respuestas** a notificaciones y la **cartera** (tamaño, cantidad de activos). ❓ Fórmula a definir en §2.4.

**Acciones**: se ofrecen **las dos**.
- **Diversificar sin vender**: la próxima plata que entre (o la que está parada) va a otra cosa. Se conecta con plata parada (§2.3): sus opciones priorizan lo que diversifica.
- **Rebalancear**: vender una parte → el usuario elige el % → `validate_order` muestra costos e impuestos → link de confirmación.
- Más `Explicame más` y `Ahora no`.

**Frecuencia**: avisa al cruzar el umbral. Lo que sigue depende de la respuesta:
- "No quiero hacer nada" → solo vuelve a avisar si la concentración sube **+10 puntos**.
- "Lo hago más adelante" → vuelve a avisar en el plazo que eligió el usuario.
- Si ese activo cae fuerte → se combina con antipánico.

### 2.6 Watcher: suba fuerte / anti-euforia (propuesto por un mentor)

Caso del mentor: *"Google sube 15%: hoy no hay una forma inteligente de sugerirle al usuario que rote parte de esa ganancia a otra inversión"*. Es el **espejo de antipánico**: Proa acompaña el pánico y la euforia.

**Disparo**: la posición gana **≥ 15% desde el precio promedio de compra** y además **aumentó su peso** en la cartera. Se coordina con concentración (§2.5) para no mandar dos avisos por lo mismo.

**Opciones**
- **Asegurar parte de la ganancia**: stop loss o take profit (`create_stop_loss_or_take_profit` vía link de confirmación).
- **Rotar una parte** (el usuario elige el %) hacia alguno de estos destinos:
  - huecos de la cartera (sector, país/moneda o tipo que falta según el perfil)
  - mismo sector, otro activo
  - otro sector
  - renta fija
  - efectivo (queda parado o va a un FCI money market, según la preferencia del onboarding)
- **Tomar ganancia a efectivo**: ese saldo queda **reservado** (no dispara plata parada como si fuera olvido) y Proa avisa cuando aparece una oportunidad para invertirlo.
  - **Recompra**: si **la misma acción cae fuerte** desde el precio de venta, Proa sugiere recomprarla.
  - Qué cuenta como "fuerte" depende del **temperamento** del usuario según su historial (§2.4): si es nervioso, el umbral es más bajo y avisa antes; si mantiene sus posiciones pase lo que pase, el umbral es más alto.

**Activos puntuales: sí, además de categorías.** Ejemplos que dio el mentor: ETFs/CEDEARs amplios (**SPY, QQQ**), **FANG+** (megacaps de moda) y **MERVAL**.
- ⚠️ CNV: igual conviene confirmar con el mentor las condiciones (idoneidad según el perfil, disclaimer).
- **Universo curado en código** (unos 20-30 instrumentos por categoría): ETFs/CEDEARs amplios (SPY, QQQ, FANG+), Argentina (MERVAL vía ARGT o FCI indexado), bonos soberanos líquidos, LECAPs, FCIs money market. **El LLM solo puede mencionar activos de esa lista** (se valida en código antes de enviar).
- **Cada aviso muestra 2-3 destinos** elegidos por perfil y huecos de la cartera, más un botón "Ver más opciones" (por el límite de 3 botones de WhatsApp).

### 2.7 Watcher: antipánico ✅

**Disparo**: caída de una posición en **1 a 5 días ≥ umbral según el `temperamento`**. Al nervioso se le avisa antes (≈ −5%) para calmarlo antes de que venda; al holder, solo ante caídas grandes (≈ −15%). El umbral se **escala por la volatilidad histórica** del activo: un −5% en un bono no es lo mismo que en una acción.

**Contenido** (los números los calcula el código)
- **Historia del activo**: cuántas caídas parecidas tuvo en los últimos 3 años, de cuántas se recuperó y en cuánto tiempo (`get_price_history`).
- **Impacto en la cartera**: cuánto bajó el total, en % y en $.
- **Historia propia del usuario**: una caída parecida que vivió, qué hizo y cómo le fue (`get_activities`).
- **Noticias / por qué cayó**: el MCP no trae noticias, así que se usa la herramienta de **búsqueda web de Claude**, con link a la fuente obligatorio. Si no hay una causa clara, el mensaje lo dice. Es lo primero que se recorta si falta tiempo.

**Acciones** (se muestran 2-3 según el perfil): `Mantener` (explicado; primero para el holder) · `Proteger con stop loss` · `Comprar más` (solo si hay efectivo libre o reservado y el perfil lo permite) · `Vender una parte` (con `validate_order`).

**Demo**: se **reproduce una caída real del pasado**. Se elige una fecha en que un activo de la cartera cayó fuerte y Proa "viaja" a ese día con los precios reales del historial. No se inventa ningún número.

### 2.8 Reglas globales de notificación

**🎯 Objetivo principal (norte del producto)**: **reducir los baches de inactividad**, los períodos en que el usuario no mira su cuenta porque la bolsa no le llama la atención. A un usuario activo no hace falta avisarle tanto; a uno inactivo, sí. Encaja con el dato del pitch: hay 24,6 M de cuentas comitentes, pero en un mes promedio solo ~1,09 M operan, menos de 1 de cada 20 (BYMA, mayo 2026). Ver la nota sobre cómo citarlo en `docs/pitch/estructura-pitch.md`.

**Presupuesto diario de avisos**: depende del **perfil** y del **día**.
- Usuario **activo** → presupuesto bajo. Usuario en **bache** → presupuesto más alto.
- **Bache = relativo al ritmo propio del usuario.** Se mide como días sin operar (`get_activities`) ni interactuar con Proa, comparados con su intervalo habitual. El MCP no muestra logins a la app.
  - **Con historial (5 operaciones o más)**: bache cuando `días sin actividad > promedio entre actividades + k × desvío` del propio usuario (`k = 2` inicial). Un usuario regular entra en bache antes que uno errático con el mismo promedio.
  - **Con poco historial**: plazo fijo de **30 días**.
  - **Aprende**: el promedio y el desvío se recalculan con cada operación; "estoy bien así" sube `k`; dos avisos ignorados duplican la espera.
  - **Respaldo**: adaptación simplificada del gráfico de control de Holtrop y Wieringa (2023) y, como plazo fijo, la *hiatus heuristic* (Artinger et al. 2018). `k` y los 30 días no están calibrados: se ajustan con datos de IOL. Fuentes en `docs/research/papers-y-evidencia.md` §7.
  - **Estado**: definido, **no implementado**.
- **Cómo reactiva Proa a alguien en bache**:
  - **"Mientras no mirabas..."**: lo que pasó con su cartera durante el bache.
  - **Momento de calendario** como excusa para escribir.
  - **Algo para aprender**, conectado con su cartera.
  - **Noticias de geopolítica** relevantes para sus activos (búsqueda web de Claude, con fuente).
- **Días de mercado extremo** (tipo "black monday") → **no hay límite**. Día extremo = **MERVAL o S&P 500 caen ≥ 5% en el día**, o el riesgo país sube fuerte.
- **Momentos de calendario con más avisos** (todos entran en el MVP):
  - **Aguinaldo**: el SAC se paga hasta el 30/6 (con plazo hasta los primeros días hábiles de julio) y el 18/12. ⚠️ El equipo dijo fin de julio/agosto: confirmar si se refería a esto.
  - **Pago de bonus**: varía por usuario, así que se le pregunta ("¿cuándo cobrás tu bonus?").
  - **Cierres de quarter**.
  - **Reportes de resultados** de empresas que el usuario tiene (⚠️ verificar si `get_next_corporate_events` los incluye; si no, búsqueda web).

**Avisos simultáneos**: se combinan en un solo mensaje **solo si las acciones entran en los 3 botones de WhatsApp**. Si no, van en **mensajes separados**.

**Prioridad**: **urgencia × impacto en $**. Primero lo urgente (caída en curso, suba que se puede dar vuelta); plata parada y concentración pueden esperar unas horas.

**Horarios**: los avisos urgentes, en horario de mercado (11 a 17 h). Los no urgentes, de 9 a 21. **Silencio de 21 a 9**: lo que surge de noche espera a la mañana.

### 2.4 Personalización y perfiles (el corazón del producto)

**Representación**: **dimensiones numéricas** calculadas en código (mueven los umbrales) + un **arquetipo** con nombre (lo que ve el usuario y se muestra en la demo).

**Señales que alimentan el perfil**
1. **Historial de operaciones en IOL** (`get_activities`): ventas en caídas, cuánto mantiene cada posición, frecuencia de operaciones, instrumentos que usa, plata parada.
2. **Respuestas a notificaciones**: qué toca, el motivo de "Ahora no", si ignora y cuánto tarda en reaccionar.
3. **Onboarding**: horizonte, tolerancia a perder 20%, conocimiento y si prefiere el efectivo parado o en un FCI money market.
4. **Cartera actual**: composición, tamaño, cantidad de activos, monedas y tipos.

**Arranque**: al vincular la cuenta, Proa **lee el historial de IOL** y arranca con el perfil ya calculado ("Ya te conozco: en la caída de marzo no vendiste 💎"). Es un momento fuerte de la demo.

**Transparencia**: el perfil es **visible y editable** ("Proa te ve como: Holder de acero 💎 · riesgo moderado"). Si el usuario lo corrige, la corrección pesa en el cálculo.

**Dimensiones** ✅

| Dimensión | Rango | Se calcula con | Mueve |
|---|---|---|---|
| `riesgo` | 0-100 | Onboarding (tolerancia, horizonte) + % de renta variable en la cartera | Umbral de concentración; tipos de destino ofrecidos |
| `temperamento` | 0 (nervioso) a 100 (holder) | Ventas en caídas, tiempo que mantiene posiciones, reacción a avisos de caída | Umbral de recompra y de antipánico |
| `conocimiento` | 0-3 | Onboarding + instrumentos usados + conceptos vistos | Nivel de las explicaciones |
| `liquidez` | 0-100 | Onboarding (efectivo) + motivos de "Ahora no" en plata parada | Umbral y re-avisos de plata parada |
| `rotacion` | 0-100 | Frecuencia de operaciones + cuántos "Hacerlo" vs "No hacer nada" | Frecuencia de avisos de anti-euforia y rotación |

**Arquetipos** ✅: 🐢 Ahorrista cauto · 💎 Holder de acero · ⚡ Trader inquieto · 🧭 Explorador · 🎯 Estratega. Se asignan en código según las dimensiones.

**Reglas de cálculo** ✅
- **Pesa más lo que hace que lo que dice**: comportamiento ~70%, onboarding ~30%. Si se contradicen, Proa lo dice con tacto ("Dijiste que bancabas caídas, pero en marzo vendiste. Te voy a cuidar un poco más").
- **Se actualiza un poco con cada señal** (media móvil exponencial): cada respuesta u operación mueve la dimensión unos puntos. En la demo, el perfil cambia en vivo.
- La corrección manual del usuario es una señal de peso alto.

### Formato de cada mensaje proactivo
1. **Qué pasó**, con números concretos de la cuenta
2. **Por qué le importa** (plata, riesgo)
3. **Un concepto** en 1 o 2 líneas, solo si no lo vio antes
4. **Opciones, nunca "comprá X"**: `Explicame más` · `Simular` · `Hacerlo` · `Ahora no`
5. Cierre: "Info educativa, no es asesoramiento."

## 3. Principios de diseño (no negociables)

1. **Detección determinística + explicación con LLM.** Los watchers son código puro sobre datos del MCP. El LLM **no decide cuándo molestar** y **no calcula números**: solo redacta, adapta el nivel y conversa.
2. **Los números vienen del MCP o del código, nunca del LLM.** Si falta un dato, el mensaje lo dice.
3. **Proactivo y calibrado a cada usuario.** Proa avisa sobre riesgos *y* oportunidades (recompras, destinos para el efectivo), pero cada umbral se ajusta al perfil y al historial del usuario. El ruido se controla con un límite diario y con personalización, no prohibiendo tipos de aviso. *(Cambiado a las 12:45: antes prohibía los avisos por oportunidad de mercado. La respuesta del pitch sobre la FCA en `docs/` quedó obsoleta.)*
4. **Humano en el loop.** El agente nunca opera solo.
5. **La demo es el producto.** Lo que no se ve en la demo no existe para el jurado.

## 4. Guardrails (seguridad y compliance)

- El MCP se vincula en modo **"Confirmar operaciones"** o **"Solo lectura"**. Nunca "Automático". *(Excepción de la hackathon: contra el simulador se vinculó en modo Automático, porque la cuenta no tiene dinero real y la confirmación la exige el código de Proa: estimar → resumen → "✅ Confirmar". Con dinero real corresponde "Confirmar operaciones".)*
- Siempre `validate_*` antes de cualquier `place_*`, mostrando costos.
- **Prohibido para el agente y para cualquier código del repo**: ejecutar `accept_ddjj`.
- **Operaciones durante el desarrollo**: solo contra el **simulador** (MCP o API con la cuenta del equipo). **Nunca** por la web de IOL ni con una cuenta personal fuera del simulador. Antes de mandar la primera orden real al simulador, verificar que el token o las credenciales corresponden a la cuenta dada de alta.
- Allowlist de tools del MCP explícita en el código (lectura + `validate_*` por defecto).
- Los activos que nombra Proa salen del universo curado (§2.6); si el LLM menciona otro, el mensaje se rechaza y se regenera.
- Anti-spam: máximo N mensajes por día, dedupe por evento, "Ahora no" que silencia.
- Log de cada mensaje enviado con su evento disparador (auditable).

## 5. Arquitectura (propuesta, se confirma en el ping-pong)

```
scheduler / botón "⏩ avanzar el tiempo"
  → Fetcher (MCP o REST) → snapshot JSON (y se guarda en fixtures/)
  → Watchers (Python puro) → Eventos {tipo, impacto_ars, datos, concepto}
  → Priorizador + anti-spam
  → Redactor LLM (Claude) con perfil/nivel → texto
  → Bot (Telegram) con botones → callbacks: explicar / simular (validate_*) / hacer (link IOL) / ahora no
```

Acceso a datos (detalle en [`docs/tech/arquitectura.md`](docs/tech/arquitectura.md)):
- **A**. Cliente MCP propio (SDK `mcp`, Streamable HTTP + OAuth PKCE con DCR).
- **B**. Conector MCP de la API de Anthropic (`mcp_servers` + `mcp_toolset` con allowlist). Requiere el token OAuth igual.
- **C**. REST de IOL (`api.iolinversiones.com`, password grant). **No es el MCP**: solo como fallback del loop de datos.

## 6. Stack

- **Python 3.12** con **uv** (`uv sync`, `uv run ...`).
- Libs previstas: `mcp`, `anthropic`, `python-telegram-bot` (o `httpx` contra la Bot API), `pydantic`, `apscheduler`, `pytest`.
- LLM: `claude-sonnet-5-5` para redactar; `claude-opus-5-5` para la conversación si sobra tiempo.
- Web: **FastAPI** en el mismo proceso. Sirve el panel de operador, la vista de impacto y el webhook de WhatsApp. HTML con Jinja + HTMX, sin build de frontend.
- Estado: `state.json` o SQLite. Sin infra.

## 7. Estructura del repo

Ver la sección "Estructura" de `README.md`: es la versión actualizada.

**Contrato clave**: `app/snapshot.py`. Integración produce un `Snapshot`; watchers, perfil y demo solo leen eso.

## 8. Convenciones de trabajo

- `main` **siempre corre**. Commits chicos y seguidos, mensajes en español, en imperativo.
- **Nunca commitear secretos**: `.env`, tokens OAuth, credenciales de IOL, token del bot. Están en `.gitignore`.
- **Fixtures**: antes de commitear un snapshot real, quitar datos personales (número de cuenta, nombre, DNI/CUIT).
- Los watchers llevan test con fixture. El resto, test solo si es barato.
- Textos al usuario en **español rioplatense**, breves (máx. 6 líneas), cálidos y sin jerga innecesaria.
- Code freeze a las **17:00**. Después, solo bugs de la demo.
- Si un agente de código no está seguro de si algo opera con plata real, **pregunta antes**.
- Toda decisión nueva de producto o arquitectura se escribe en este archivo (secciones 2, 5, 9 y 10).
- Antes de tocar la integración con IOL, leer `docs/tech/iol-mcp-y-api.md`, que separa lo verificado de lo inferido.
- Correr todo con `uv run`. Tests: `uv run pytest`.
- Nunca leer, imprimir ni loguear el contenido de `.env` ni los tokens.

## 9. Decisiones pendientes (ping-pong)

Se van completando y moviendo a las secciones de arriba.

- [x] Nombre del producto → Proa
- [x] Canal → Telegram + WhatsApp con timebox
- [x] Héroe de la demo → plata parada
- [x] Watchers → nivel 1 y nivel 2 (§2.1)
- [ ] Camino de acceso a datos: probar primero la REST del simulador (`scripts/probe_iol.py`), después el MCP
- [x] "Explicame más" → chat abierto con MCP
- [x] UI web → panel de operador + vista de impacto (FastAPI)
- [x] Personalización → onboarding + glosario vivo
- [x] API key de LLM → la personal de un integrante
- [x] Detalle de plata parada (§2.3)
- [x] Watcher concentración (falta la fórmula del umbral, en §2.4)
- [x] Watcher suba fuerte / anti-euforia (§2.6)
- [x] Público: inactivos + activos a mantener (§2). Pitch actualizado en `docs/pitch/puntos-clave.md`
- [ ] 🗣️ Preguntar al mentor: ¿IOL acepta que el agente nombre activos puntuales? ¿Con qué condiciones?
- [x] Watcher antipánico (§2.7)
- [x] Reglas globales: prioridad, horarios y simultáneos (§2.8)
- [x] Reglas globales: bache, día extremo y calendario
- [ ] Watchers de nivel 2: cobro que viene y resumen semanal (¿se fusiona con "mientras no mirabas"?)
- [ ] Contenido exacto del onboarding
- [x] Personalización: estructura, señales, arranque y transparencia (§2.4)
- [x] Personalización: dimensiones, arquetipos, pesos y velocidad
- [ ] Roles del equipo (propuesta en §11)
- [x] Criterios de evaluación y horarios (§1)
- [x] Deploy → Railway
- [ ] ¿El simulador mueve precios hoy?
- [ ] Verificar cómo devuelve el MCP el link de confirmación en modo "Confirmar operaciones" y si funciona con el mercado cerrado
- [x] Repo en GitHub → `github.com/jicanta/proa`, público desde las 17:00

## 10. Registro de decisiones

| Hora | Decisión | Por qué |
|---|---|---|
| 09:50 | Idea: agente proactivo para principiantes | Diferencia frente a los "chats más" que harán otros equipos; le sirve al negocio de IOL (activación y retención) |
| 09:50 | Detección determinística + LLM que redacta | Sin números inventados, auditable, defendible ante compliance |
| 11:20 | Nombre: **Proa** | Corto; "proactivo" está en el nombre |
| 11:20 | Héroe de la demo: **plata parada** | Pega en activación (cuentas fondeadas que no invierten) y se demuestra con datos reales aunque el mercado esté cerrado |
| 11:30 | Canal agnóstico: Telegram ya, WhatsApp con timebox hasta las 13:30 | WhatsApp es más masivo en AR, pero el setup y el webhook son riesgosos |
| 11:30 | 5 watchers repartidos en 2 niveles | El equipo quiere los 5; el nivel 1 asegura la demo |
| 11:30 | "Explicame más" = chat abierto con el MCP | El MCP es protagonista de la parte de IA |
| 11:40 | Panel web de operador para disparar escenarios | El mercado está cerrado; la demo no debe mostrar comandos raros en el chat |
| 11:40 | Onboarding de 3 preguntas + glosario vivo | Personalización visible; se parece al test de perfil del inversor de la CNV |
| 11:40 | FastAPI único (panel + impacto + webhook de WhatsApp) | Un solo proceso, sin build de frontend |
| 11:50 | "Hacerlo" confirma en vivo una caución chica | Es el cierre más potente; riesgo mínimo con humano en el loop |

## 11. Reparto propuesto (a confirmar)

| Rol | Primeras 2 horas (hasta el hito de las 13:00) | Después |
|---|---|---|
| **P1 Integración IOL** | Probar el MCP (inspector → token) · `iol_client.py` · guardar fixtures anonimizados | `validate_*` → link de confirmación · probar caución con el mercado cerrado |
| **P2 Cerebro** | `snapshot.py` (contrato) · watcher plata parada contra fixtures · `writer.py` | Concentración y antipánico · onboarding + glosario · chat abierto con MCP |
| **P3 Producto y demo** | Bot de Telegram + botones · esqueleto FastAPI del panel | Timebox de WhatsApp (hasta 13:30) · escenarios de demo · vista de impacto · pitch y video |

**Hito 13:00**: un mensaje real de plata parada, generado por Proa con datos del MCP, llega al celular.
| 12:00 | Umbral de plata parada = max(2% de la cuenta, $15k) + aviso suave a los 7 días por debajo del umbral | Escala con el tamaño de la cuenta y no ignora a las cuentas chicas |
| 12:00 | USD: solo si vienen de flujos internos de IOL | Respeta los dólares de ahorro; avisa solo de la plata invertida que quedó parada |
| 12:00 | En "Hacerlo" el monto lo elige el usuario | El agente no decide por él |
| 12:10 | Plata parada cerrada: 3 días hábiles, piso de $1k, "Ahora no" con motivo, USD solo de flujos internos | Avisos relevantes, sin insistir y aprendiendo del usuario |
| 12:20 | Concentración en 3 ejes (activo, sector, país/moneda), con umbral dinámico | La exposición real no se ve solo por activo |
| 12:20 | Nuevo watcher: suba fuerte / anti-euforia, con rotación | Pedido del mentor; es el espejo de antipánico |
| 12:35 | Anti-euforia: disparo por +15% desde la compra y más peso en la cartera; rotación con 5 destinos | Ganancia concreta del usuario, no ruido de mercado |
| 12:35 | Proa nombra activos puntuales además de categorías (SPY, QQQ, FANG+, MERVAL) | Pedido del mentor: más accionable |
| 12:35 | Onboarding suma la pregunta: ¿efectivo parado o en money market? | Define el destino "efectivo" y la plata reservada |
| 12:45 | **Se elimina la regla de no avisar oportunidades.** Proa avisa riesgos y oportunidades, calibrados por perfil e historial | Decisión del equipo: más proactivo y accionable |
| 12:45 | Universo curado de activos en código, 2-3 destinos por aviso | Auditable; el LLM no puede inventar activos |
| 12:45 | Umbral de recompra según el temperamento del usuario | Nervioso → avisa antes; holder → más tolerancia |
| 12:55 | Perfil = dimensiones + arquetipo; arranca leyendo el historial de IOL; visible y editable | Personalización real desde el día 1, transparente y auditable |
| 13:00 | 5 dimensiones y 5 arquetipos; el comportamiento pesa 70%; actualización con media móvil | Lo que el usuario hace predice mejor que lo que dice; el cambio de perfil se ve en vivo |
| 13:10 | Antipánico: umbral según temperamento y volatilidad; 4 tipos de contexto (noticias con búsqueda web); 4 acciones | Calma al nervioso a tiempo y suma la oportunidad de promediar |
| 13:10 | Demo de caídas = reproducir una caída real pasada | Ningún número inventado en la demo |
| 13:20 | **Norte del producto: reducir los baches de inactividad** | Usuario activo = avisar menos; usuario inactivo = avisar más |
| 13:20 | Presupuesto de avisos según perfil y día; sin límite en días extremos; más avisos en momentos de calendario (aguinaldo, bonus, quarters, reportes) | La plata nueva y los eventos de mercado son los mejores momentos para reactivar |
| 13:20 | Prioridad urgencia × $; horario de mercado + silencio nocturno; simultáneos separados si no entran en 3 botones | |
| 13:30 | Bache relativo al ritmo del usuario; 4 tácticas de reactivación; día extremo = índice −5%; 4 momentos de calendario | Reactivar con motivos reales, no con spam |
| 13:05 | Se opera contra el simulador; la demo usa personas demo para historial y posiciones | La cuenta del simulador arranca vacía y sin riesgo |

## 12. Plan de hoy: el recorte (congelado 13:05)

### Se construye
| # | Pieza | Datos | Tools de IOL |
|---|---|---|---|
| 1 | **Conexión al simulador** → `Snapshot` real de la cuenta del equipo | Reales (simulador) | `get_balance`, `get_portfolio`, `get_activities` |
| 2 | **Perfil**: onboarding + "ya te conozco" a partir del historial, con **2 personas demo** (💎 holder y ⚡ inquieto) cuyos historiales usan **precios reales** | Personas: historial armado; precios reales | `get_price_history`, `get_asset_info` |
| 3 | **Plata parada** sobre la cuenta real del simulador; `Hacerlo` **ejecuta** la caución o el FCI en el simulador | Reales | `get_caucion_rates`, `get_fci_funds`, `validate_caucion`, `place_caucion`, `validate_fci_subscription`, `subscribe_fci` |
| 4 | **Antipánico**: se reproduce una caída real pasada sobre una persona demo | Precios reales | `get_price_history`, `get_asset_quote`, `create_stop_loss_or_take_profit` |
| 5 | **Anti-euforia + rotación**: una persona "compró" en el pasado y hoy gana ≥ 15%; se rota a destinos del universo curado, **ejecutando** en el simulador | Precios reales | `validate_order`, `place_order` |
| 6 | **Redactor con Claude** + chat "Explicame más" con las tools de lectura del MCP | | MCP connector |
| 7 | **Telegram** (botones) + **panel de operador** | | |
| 8 | **Deploy** (20% de la nota) | | |

**Wow de personalización**: el **mismo evento** (por ejemplo, la caída) genera mensajes y opciones distintos para la persona holder y para la inquieta.

### Va al pitch como roadmap
Concentración en 3 ejes · USD por origen y colchón · motor de baches y calendario (aguinaldo, reportes, quarters) · noticias con búsqueda web · recompra opt-in · WhatsApp.

### Reparto (propuesta)
| Bloque | P1 Integración IOL | P2 Cerebro (+ Claude Code) | P3 Producto y demo |
|---|---|---|---|
| 13:05-14:00 | Conectar MCP (OAuth con el inspector) y API (password grant) a la cuenta del simulador. `app/iol_client.py` → `Snapshot`. Guardar un snapshot real en `fixtures/` | `market.py`, watchers de plata parada, antipánico y anti-euforia con tests | Bot de Telegram (envío + botones + callbacks) y API key del LLM |
| 14:00-15:30 | Acciones: `validate_*` → `place_*` (caución, FCI, orden, stop loss) en el simulador | Perfil (dimensiones + arquetipo), personas demo, universo curado, motor de prioridad | Redactor con Claude (prompts por nivel y perfil), chat "Explicame más", panel de operador |
| 15:30-16:30 | **Deploy** | Integración end-to-end con datos reales | Guion del pitch y slides |
| 16:30-17:00 | Bugs de la demo | Bugs de la demo | **Grabar video de backup** |
| 13:20 | Deploy en Railway; LLM con la API key personal; la cuenta del simulador está activa | Proceso persistente sin infra extra |
| 14:05 | Acceso a datos por la **API REST** (password grant), no por el MCP | Funciona sin navegador y las bases aceptan "MCP o API" |
| 14:05 | "Proteger con stop loss" → **piso de precio vigilado por Proa** | La REST no tiene stop loss (solo el MCP); el piso avisa y el usuario decide |
| 14:05 | Plata parada ofrece solo **caución** | La REST no lista fondos comunes; la caución se estima y ejecuta por REST |
| 14:05 | Personas demo sobre **GOOGL** con precios reales | Sus caídas históricas dan un buen contraste entre holder y nervioso |
| 14:26 | Foco: reactivar inactivos, mantener activos y aumentar operaciones; el usuario ya no es solo el principiante | Es el problema que planteó el juez; más operaciones es la métrica de negocio de IOL |
| 14:58 | Bache = promedio + k × desvío del propio usuario (k = 2); con poco historial, plazo fijo de 30 días | Tiene respaldo en la literatura de reactivación (Holtrop y Wieringa 2023; hiatus heuristic); reemplaza el "1,5 × ritmo" sin fuente |

| 15:00 | Plata parada compara con los fondos de dinero de Mercado Pago, Ualá, Balanz y Cocos (TNA del último día, datos de CAFCI) | La competencia real del saldo quieto son las cuentas que rinden solas. Se apaga con `PROA_BENCHMARKS=off` |

| 15:40 | Calendario construido: aguinaldo, trimestre, elecciones, resultados (Nasdaq) y cobros (MCP de IOL) | Fechas reales que dan un motivo para escribir; el aguinaldo del 18/12 cae en la semana de la demo |
| 15:40 | Frases de recomendación prohibidas y validadas en código; "no hacer nada" siempre figura como opción | Proa informa y muestra opciones; no dice qué conviene |

| 15:55 | **Proa informa, no recomienda**: listas generales (no por perfil), mismas opciones para todos, consentimiento inicial, frases de recomendación bloqueadas | RG CNV 1002/2024: asesoramiento = recomendación personalizada según las circunstancias del cliente. Ver `docs/research/cumplimiento.md` |
| 15:55 | El perfil mueve umbrales, tono, nivel y qué historia se muestra; **ya no** el orden de destinos ni las opciones | Lo mismo |

| 16:25 | Aviso de usuario inactivo: 30 días sin operar para quien venía operando seguido (3+ operaciones en 6 meses) | Es el "bache" del norte del producto; al holder no le avisa |
| 17:00 | El panel puede **fijar el chat** conectado; los botones de un chat que no es el conectado no hacen nada | Los jurados prueban el bot antes de la demo: sin esto, otro `/start` se quedaba con el chat y un toque en un botón viejo llegaba al celular de la demo |
| 17:05 | Repo público y contraseña del panel en el README (decisión del equipo; es la única credencial que se publica) | Los jurados lo prueban solos antes de decidir quién presenta. El panel dispara escenarios pero no puede operar: las operaciones se confirman desde el chat conectado |

## 13. Estado (construido a las 14:50; actualizado a las 17:10)

**Construido y verificado contra el simulador**
- Snapshot real de la cuenta (`app/iol_client.py`): saldos, posiciones, movimientos, órdenes, historial de 3 años, tasa de caución, dólar MEP.
- Watchers de plata parada, antipánico y anti-euforia, con el perfil moviendo umbrales y opciones.
- Perfil con 5 dimensiones y arquetipo; "ya te conozco" a partir del historial.
- Redactor con Claude (`claude-opus-5-5`, esfuerzo bajo, ~2-3 s) y validación en código.
- Operaciones reales en el simulador: compra de 119 GOOGL (orden 24539) y caución de $100.000 a 1 día (orden 24540).
- Bot de Telegram con todos los flujos, panel de operador y vista de impacto.
- MCP de IOL: el chat usa sus tools de lectura en vivo y "Proteger" crea un stop loss real.
- Silencio nocturno (21 a 9) en el loop proactivo.
- Imagen Docker probada en local.

**Particularidades de la API de IOL (verificadas)**
- `POST /broker/orders/estimate`: las **compras por `notional`** y las **ventas por `quantity`**. La otra combinación devuelve 422.
- `/broker/accounts/activities` no trae el símbolo de las compras y ventas; `/activities/operations` sí.
- `/bars` devuelve una barra por día más muchos ticks del día en curso: se deja el último por fecha.
- Caución: mínimo $100.000; `repos/quotes` da la tasa en % (20 = 20% anual); el `bid` es lo que cobra quien coloca.
- El simulador mueve precios en sábado y liquida la caución al instante (el saldo no baja).
- La REST no lista fondos comunes ni tiene stop loss: eso está solo en el MCP.
- **Los bonos cotizan cada 100 nominales** (`lot_size: 100`): valor = cantidad × precio / 100. El `total_cost` que devuelve IOL para bonos viene multiplicado por 100: no usarlo.
- MCP: el token dura 15 minutos y se renueva con refresh token; `term` va en minúscula (`t1`); el precio de un stop loss tiene que ser múltiplo de $0,05; esta cuenta solo admite stop loss por precio, vendido a mercado.

**Verificación (14:50)**
- `uv run pytest`: 62 tests a las 17:10 (eran 40 a las 14:50).
- `scripts/e2e_live.py`: 22 de 22 verificaciones contra IOL, Claude y el MCP reales. En la corrida completa se ejecutaron en el simulador una caución de $2.258.379, un stop loss por MCP (borrado después) y una rotación (venta de 11 GOOGL, compra de 103 nominales de AL30).
- La cuenta del simulador quedó con 108 GOOGL, 103 AL30, dos cauciones que vencen el 13/12 y sin stop loss activos.

**Pendiente**
- [x] Deploy en Railway: https://proa-production-62377e06.up.railway.app. Verificado 15:24 con el autochequeo de `/health`: API de IOL, 42 tools del MCP, bot, key de Claude, ejecución en simulador y volumen `/data`. **No correr Proa en local con el token de @Varela32bot mientras el deploy esté arriba.**
- Redeploy desde cualquier máquina: `bash scripts/redeploy.sh` (necesita `RAILWAY_TOKEN` en `.env`). Revisión: `bash scripts/railway_check.sh`.
- La autorización del MCP de IOL vive **solo en el deploy** (IOL rota el refresh token en cada renovación). Para usar el MCP en local hace falta otro login con `scripts/mcp_login.py`.
- [ ] Probar a mano los flujos en Telegram contra el deploy.
- [ ] Video de respaldo y ensayo del pitch.
- [ ] No construido (roadmap): concentración, dólares por origen, bache relativo al ritmo de cada usuario, WhatsApp. El aviso de usuario inactivo sí se construyó (16:25).

**Cómo correr**: ver `README.md`. En local: `PROA_TRADING=simulador uv run uvicorn app.web:app --port 8000 --reload`.
