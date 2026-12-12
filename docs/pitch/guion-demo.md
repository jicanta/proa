# Guion de la demo en vivo (3 minutos)

Dos pantallas a la vista: el **panel** (https://proa-production-62377e06.up.railway.app, usuario `proa`) y el **chat de Telegram** con @Varela32bot en el celular proyectado.

La idea es que el jurado vea las dos caras a la vez: lo que recibe el usuario y lo que Proa hace por dentro (la columna "Actividad en vivo").

## Antes de subir

1. En Telegram, desde el celular de la demo: `/start` → "Acepto y empiezo" → las 4 preguntas → "Sí, soy así". Ese celular pasa a ser el chat conectado, aunque antes lo haya usado un jurado.
2. En el panel: **🔒 Fijar o liberar el chat**, hasta que la etiqueta de arriba diga "chat fijado 🔒". Desde ahí ningún otro celular se queda con el chat ni mueve nada, y el celular de la demo puede mandar `/start` de nuevo sin problema.
3. En el panel: **Reiniciar la demo** y dejar elegido **Cuenta real del simulador**.
4. Revisar las etiquetas de arriba: API de IOL, MCP de IOL · 42 tools, Claude y chat conectado, todas en verde.
5. Celular con brillo alto, sin notificaciones de otras apps.

## El recorrido

| # | Tiempo | Qué hacés | Qué se ve | Qué decís |
|---|---|---|---|---|
| 1 | 20 s | Mostrás la franja de 6 pasos del panel | Los contadores en cero | "Proa lee tu cuenta por la API de IOL, detecta con reglas, Claude redacta, el código valida, te escribe, y vos confirmás. Ahora lo ven pasar." |
| 2 | 40 s | **Cuenta real** → elegís **18/12/2026 · aguinaldo** → **⏩ Fecha de calendario** | En el panel: las llamadas a IOL, "Regla cumplida", "Claude → validado". En el celular: el aviso | "Nadie le preguntó nada. El aguinaldo se paga este viernes: Proa usa una fecha real como motivo para escribir, con el saldo y la tasa de hoy." |
| 3 | 40 s | **Tomi ⚡** → **⏩ Pasa un mes sin operar** | A Tomi le llega "Hace 31 días que no operás…" con lo que pasó con su cartera | "Tomi operaba seguido y dejó de hacerlo. Proa le cuenta qué pasó mientras no miraba, con sus números. Este es el bache que queremos cerrar." |
| 4 | 20 s | **Sofi 💎** → **⏩ Pasa un mes sin operar** | El panel dice "no es un bache y no manda aviso" | "Sofi compró una vez y no tocó más. Para ella, un mes sin operar es normal: no la molesta." |
| 5 | 40 s | **Tomi ⚡** → caída del **25/09/2025** → **⏩ Caída real** → después **Sofi 💎** → la misma caída | A Tomi le llega un aviso que lo tranquiliza. A Sofi le llega otro, centrado en el dato del precio. Los botones son los mismos | "La misma caída real, dos mensajes. Tomi vendió en cada caída: Proa lo acompaña para que no decida apurado. Sofi nunca vendió: le cuenta a cuánto cotiza hoy. No le dice a ninguno qué hacer." |
| 6 | 10 s | Volvés a la franja de arriba | Los contadores | "Cada número salió de IOL, cada texto pasó por el validador y nada se ejecuta sin confirmación." |

### Si sobra tiempo o lo piden

- **Del aviso a la operación:** **Cuenta real** → **⏩ Pasan 5 días con la plata quieta** → en el chat *Simular* → *Hacerlo* → *25%* → *✅ Confirmar*. Se ve la orden ejecutada en el simulador.
- **El MCP de IOL en el chat:** escribir "¿Qué fondos de dinero hay en IOL y cuánto paga la caución a 7 días?". En el panel aparecen en violeta las tools que eligió Claude.
- **Rotación (el caso del mentor):** **Sofi 💎** → **⏩ Suba fuerte** → *Rotar una parte* → *SPY* → *10%* → *✅ Confirmar*.
- **Stop loss real:** en el aviso de caída de Tomi, *Proteger* → *10% abajo* → *✅ Confirmar*.

## Si algo falla

- **No llega el mensaje:** mirá la "Actividad en vivo". Si dice "Mensaje enviado", es el celular; si no, tocá el botón de nuevo.
- **Claude tarda o falla:** el aviso sale igual con la plantilla; el panel lo muestra como "RECHAZADO → se envía la plantilla" o sin la línea de Claude.
- **IOL rechaza una operación:** el bot lo dice y no se ejecuta nada. Seguí con el paso siguiente.
- **Se cae todo:** video de respaldo.

## Para los ensayos

- En los pasos 3 y 6 podés tocar **Cancelar** en lugar de Confirmar, para no mover la cuenta en cada ensayo. En la demo de verdad, confirmá.
- Si creás un stop loss con **Proteger**, queda activo en la cuenta del simulador.
- No mandes `/start` durante la demo: reinicia el onboarding.
- Al terminar, tocá de nuevo **🔒 Fijar o liberar el chat** para que el jurado pueda seguir probando: sin fijar, el bot atiende al último que mandó `/start`.
