# Guion de la demo en vivo (3 minutos)

Dos pantallas a la vista: el **panel** (https://proa-production-62377e06.up.railway.app, usuario `proa`) y el **chat de Telegram** con @Varela32bot en el celular proyectado.

La idea es que el jurado vea las dos caras a la vez: lo que recibe el usuario y lo que Proa hace por dentro (la columna "Actividad en vivo").

## Antes de subir

1. En Telegram: `/start` → "Acepto y empiezo" → las 4 preguntas → "Sí, soy así".
2. En el panel: **Reiniciar la demo** y dejar elegido **Cuenta real del simulador**.
3. Revisar las etiquetas de arriba: API de IOL, MCP de IOL · 42 tools, Claude y chat conectado, todas en verde.
4. Celular con brillo alto, sin notificaciones de otras apps.

## El recorrido

| # | Tiempo | Qué hacés | Qué se ve | Qué decís |
|---|---|---|---|---|
| 1 | 20 s | Mostrás la franja de 6 pasos del panel | Los contadores en cero | "Proa lee tu cuenta por la API de IOL, detecta con reglas, Claude redacta, el código valida, te escribe, y vos confirmás. Ahora lo ven pasar." |
| 2 | 40 s | **⏩ Pasan 5 días con la plata quieta** | En el panel: las llamadas a IOL, "Regla cumplida", "Claude → validado". En el celular: llega el aviso | "Nadie le preguntó nada. Los números son de la cuenta, las tasas son de hoy, y compara con Mercado Pago sin decir qué conviene." |
| 3 | 30 s | En el chat: **Simular** → **Hacerlo** → **25%** → **✅ Confirmar** | Costos reales; después "Orden: ejecutada en el simulador" y sube "puestos a rendir" | "Primero ve los costos. Nada se ejecuta sin su confirmación. Dos toques y la plata dejó de estar quieta." |
| 4 | 30 s | Escribís en el chat: **¿Qué fondos de dinero hay en IOL y cuánto paga la caución a 7 días?** | En el panel aparecen en violeta las tools del MCP que eligió Claude | "Acá Claude usa el MCP de IOL: decide qué consultar y lo consulta en vivo. Solo tiene habilitadas las tools de lectura." |
| 5 | 40 s | **Tomi ⚡** → elegís la caída del **25/09/2025** → **⏩ Caída real** → después **Sofi 💎** → la misma caída | A Tomi le llega el aviso. Con Sofi el panel dice "Regla NO cumplida: Proa no escribe" | "La misma caída real. Tomi vendió en cada caída, así que le avisa antes. Sofi nunca vendió: no la molesta. Lo que hacés pesa más que lo que decís." |
| 6 | 30 s | Con **Sofi 💎**: **⏩ Suba fuerte** → **Rotar una parte** → **SPY** → **10%** → **✅ Confirmar** | Dos órdenes en el panel: venta de GOOGL y compra de SPY | "El caso que nos planteó el mentor: sube fuerte y nadie te dice nada. Proa muestra una lista general, no una recomendación, y vos elegís." |
| 7 | 20 s | **Cuenta real** → elegís **18/12/2026 · aguinaldo** → **⏩ Fecha de calendario** | Llega el aviso del aguinaldo | "Esto es para los baches: fechas reales que dan un motivo para escribir. El aguinaldo se paga este viernes." |
| 8 | 10 s | Volvés a la franja de arriba | Los contadores | "En tres minutos: tantas llamadas a la API, tantas al MCP, cada texto validado y cada operación confirmada por el usuario." |

## Si algo falla

- **No llega el mensaje:** mirá la "Actividad en vivo". Si dice "Mensaje enviado", es el celular; si no, tocá el botón de nuevo.
- **Claude tarda o falla:** el aviso sale igual con la plantilla; el panel lo muestra como "RECHAZADO → se envía la plantilla" o sin la línea de Claude.
- **IOL rechaza una operación:** el bot lo dice y no se ejecuta nada. Seguí con el paso siguiente.
- **Se cae todo:** video de respaldo.

## Para los ensayos

- En los pasos 3 y 6 podés tocar **Cancelar** en lugar de Confirmar, para no mover la cuenta en cada ensayo. En la demo de verdad, confirmá.
- Si creás un stop loss con **Proteger**, queda activo en la cuenta del simulador.
- No mandes `/start` durante la demo: reinicia el onboarding.
- Si el jurado quiere probarlo, que use otro celular después de la presentación: el bot atiende al último que mandó `/start`.
