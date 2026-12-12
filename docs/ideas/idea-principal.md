# Idea principal: el agente proactivo para inversores principiantes

> Nombres posibles: **Proa** (proactivo, y la proa va adelante), **Che IOL**, **Brújula**, **Sereno**, **Copiloto**. Elegir uno en 2 minutos, no más.

## El problema

- El principiante **no sabe qué preguntar**. Un chatbot reactivo (incluido el MCP de IOL conectado a Claude o ChatGPT) le sirve al que ya sabe. Al que no sabe, no.
- En Argentina la plata quieta pierde contra la inflación. Muchos abren cuenta, depositan y **dejan el saldo parado** (o ni siquiera depositan).
- Cuando algo pasa (una caída, un dividendo, una orden parcial, un bono que paga), el principiante **no se entera, no lo entiende o reacciona mal**: vende en pánico, sobreopera, no diversifica.
- La educación financiera genérica (cursos, videos) no funciona bien. Lo que funciona es **aprender en el momento, con tu propia plata**: *just-in-time learning*. Evidencia en [research/papers-y-evidencia.md](../research/papers-y-evidencia.md).

## La solución

Un agente que **monitorea la cuenta de IOL en segundo plano**, detecta *momentos que importan* y **te escribe primero** (Telegram/WhatsApp) con:

1. **Qué pasó**, en criollo y en números concretos de tu cuenta
2. **Por qué te importa** (cuánta plata, qué riesgo)
3. **Un concepto aprendido** (micro-lección de 2 líneas, adaptada a tu nivel)
4. **Opciones**, nunca "comprá X": botones del tipo `Explicame más` · `Simular` · `Hacerlo` · `Ahora no`
5. Si elegís `Hacerlo`: **valida primero** (`validate_*` muestra costos, comisiones e impuestos) → vos confirmás → se ejecuta (modo *Confirmar operaciones* del MCP, con link de un solo uso)

## Principio de diseño clave (para el jurado técnico)

**Detección determinística + explicación con LLM.**
- Los *watchers* son reglas en código sobre datos del MCP: confiables, testeables y baratos. El LLM **no decide cuándo molestarte**.
- El LLM se usa para lo que hace bien: **explicar, personalizar el tono y el nivel, conversar**.
- Así se reducen las alucinaciones y el spam, y queda auditable. Es más fácil de defender ante compliance (CNV).

## Watchers (cada uno es un "momento que importa")

Ordenados por prioridad para el MVP. Con 3 o 4 que funcionen bien alcanza.

| # | Watcher | Tools del MCP | Mensaje ejemplo | Concepto que enseña |
|---|---|---|---|---|
| 1 | **Plata parada** 💸 | `get_balance`, `get_caucion_rates`, `get_fci_funds`, `validate_caucion` / `validate_fci_subscription` | "Tenés $250.000 sin invertir hace 6 días. Con la inflación actual pierden ~$X por mes. Una caución a 1 día te daría ~$Y mañana. ¿Te explico qué es?" | Inflación, tasa, caución, FCI money market |
| 2 | **Cobro que viene** 📅 | `get_next_corporate_events`, `get_fixed_income_analytics`, `get_portfolio` | "El jueves te pagan dividendos de KO: ~US$3,20. Es tu primer dividendo 🎉" | Dividendo, renta y amortización, fecha ex |
| 3 | **Caída fuerte / antipánico** 📉 | `get_portfolio`, `get_price_history`, `get_asset_quote` | "GGAL cayó 9% esta semana. En el último año tuvo 6 caídas así y se recuperó en 4. Vender por miedo suele salir caro. Opciones: no hacer nada, poner un stop loss, ver el contexto." | Volatilidad, sesgo de pérdida, stop loss |
| 4 | **Concentración** 🥚 | `get_portfolio`, `get_asset_info` | "El 78% de tu cartera está en una sola acción. Si cae 20%, tu cartera cae 16%." | Diversificación |
| 5 | **Orden ejecutada o parcial** ✅ | `get_order_status`, `get_activities` | "Tu orden de AL30 se ejecutó a medias (60 de 100). Esto pasa porque..." | Caja de puntas, liquidez |
| 6 | **Take profit / stop loss sugerido** 🎯 | `get_price_history`, `get_stop_loss_and_take_profit`, `create_stop_loss_or_take_profit` | "AAPL subió 15% desde que la compraste. ¿Querés asegurar parte de la ganancia?" | Toma de ganancias, órdenes contingentes |
| 7 | **Resumen semanal en criollo** 🗞️ | `get_portfolio`, `get_activities`, `get_price_history` | "Tu semana: +2,1%. Ganaste más que el plazo fijo. Lo que más empujó fue..." | Rendimiento vs. benchmark/inflación |
| 8 | **Bono: entendé tu flujo** 🧾 | `simulate_fixed_income_by_amount`, `get_yield_curve` | "Si ponés $100k en este bono, te paga así: [calendario]" | TIR, duration, flujo de fondos |

Los watchers 6 y 8 cubren dos de las "ideas para arrancar" del sitio (salidas automáticas y simulador de renta fija), pero **en modo proactivo**.

## Personalización: "nivel" del usuario

- **Onboarding de 3 preguntas** (horizonte, qué pasa si pierdo 20%, conocimiento) → perfil (conservador, moderado o agresivo) + nivel (0 a 3). Esto se parece al **test de perfil del inversor** que exige la CNV, y es un guiño a compliance.
- Cada mensaje usa el nivel: al nivel 0 le decimos "la caución es como un plazo fijo de 1 día"; al nivel 3 le hablamos de TNA, garantías y plazo.
- **"Glosario vivo"**: cada concepto que el usuario ya vio queda marcado, y el agente sube de nivel solo. Gamificación liviana: "Ya aprendiste 7 conceptos con tu propia plata".
- **Anti-spam**: máximo N mensajes por día, prioridad por impacto en $, horario configurable y "Ahora no" que aprende.

## Guardrails (decirlo en el pitch: el jurado es un broker regulado)

- **Información y educación, no asesoramiento personalizado**: presenta *opciones* con pros y contras, no "comprá X". Disclaimer CNV (Ley 26.831). Ver [research/mercado-argentina.md](../research/mercado-argentina.md).
- **Nunca opera solo**: modo *Confirmar operaciones* o *Solo lectura* del MCP. Siempre `validate_*` antes de `place_*`, mostrando costos.
- `accept_ddjj` jamás lo ejecuta el agente: lo acepta el humano.
- Los números salen del MCP, no del LLM. Los cálculos (inflación perdida, rendimiento) se hacen en código y el LLM solo los redacta.
- Log de cada mensaje y su "por qué" (auditable).
- **Proactivo para el bienestar, no para el engagement.** Un experimento de la FCA (UK, 2024) mostró que las push notifications de brokers **aumentaron 8% las operaciones riesgosas**, sobre todo en jóvenes sin experiencia. Por eso nuestros watchers **nunca** empujan a operar más: empujan a entender, diversificar, no entrar en pánico y no dejar la plata perdiendo contra la inflación. Es nuestra mejor respuesta al jurado, y está en [papers-y-evidencia.md](../research/papers-y-evidencia.md).
- El tono importa: la ayuda no pedida puede bajar la adopción (Harari & Amir 2025). Por eso los mensajes son cortos, con opción "Ahora no" y con un límite diario.

## Por qué le importa a IOL (business case)

- **Activación**: cuentas fondeadas que no invierten → el watcher 1 las convierte en primera inversión.
- **Retención**: el usuario que entiende lo que pasa no se va en la primera caída (watcher 3).
- **Engagement sano**: aprendizaje, no casino. Mensajes con valor, no push de marketing.
- **Más volumen operado** (cauciones, FCIs, bonos) → más ingresos por comisiones, alineados con el bien del cliente.
- **Menos tickets de soporte**: "¿por qué se ejecutó a medias mi orden?" lo explica el agente antes de que pregunten.
- Usa el MCP de IOL **en profundidad**: ~15 de sus 34 tools, en los tres modos (lectura, validación, operación).

## Demo (el momento wow)

1. Slide: "¿Qué le preguntarías a tu broker si no sabés nada de inversiones?" → silencio → "Exacto. Por eso el nuestro te habla primero."
2. **En vivo**: apretamos "⏩ avanzar el tiempo" (modo demo) → **al celular proyectado le llega un Telegram** del agente: "Tenés $X parados...".
3. Toque en `Explicame más` → respuesta a nivel 0. Toque en `Simular` → `validate_caucion` con números reales. Toque en `Hacerlo` → link de confirmación de IOL.
4. Segundo mensaje: antipánico ante una caída (si el mercado no ayuda, con datos históricos reales y un escenario reproducido).
5. Cierre: dashboard con "conceptos aprendidos" y "$ que dejaron de perder contra la inflación".

**Plan B**: video grabado del flujo completo a las 17:00 y datos *fixture* (JSON de respuestas reales del MCP guardadas) para que la demo funcione aunque se caiga el wifi o el MCP. Es sábado y el mercado está cerrado: **los precios no se mueven hoy**, así que el "modo demo" con escenarios reproducidos es obligatorio.
