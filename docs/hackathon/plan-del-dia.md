# Plan del día (11:00 a 19:00)

> Ajustar apenas sepamos la **hora de entrega** y el formato del pitch (ver preguntas en [bases.md](bases.md)). Supuesto: la entrega es ~17:30 y los pitches ~18:00.

| Hora | Qué | Hito / criterio de salida |
|---|---|---|
| 11:00 a 11:20 | Kickoff. **Preguntar criterios, jurado, entrega y pitch.** Hablar 5 min con un mentor de IOL: "¿qué les duele del cliente principiante?" | Criterios anotados en bases.md |
| 11:20 a 11:40 | Decidir nombre + 3 watchers del MVP. Definir el **formato del snapshot JSON** (contrato entre P1 y P2) | Scope congelado, nadie lo discute más |
| 11:40 a 13:00 | **Esqueleto end-to-end feo**: snapshot real (o fixture) → 1 watcher (plata parada) → LLM → mensaje en Telegram | 🎯 **13:00: llega un Telegram real generado por el agente** |
| 13:00 a 13:30 | Almuerzo (comiendo, P3 escribe el guion del pitch) | |
| 13:30 a 15:30 | Watchers 2 y 3 + niveles + botones (`Explicame más`, `Simular` con `validate_*`) | 3 watchers andando contra datos reales |
| 15:30 a 16:30 | `demo.py` (⏩ avanzar el tiempo), onboarding de 3 preguntas, pulido de mensajes. Si sobra: nota de voz semanal | La demo corre de punta a punta 2 veces seguidas sin tocar código |
| 16:30 a 17:00 | **CODE FREEZE 17:00.** Solo se tocan bugs de la demo | |
| 17:00 a 17:20 | **Grabar video de backup** de la demo (celular proyectado + terminal) | Video guardado en 2 lugares |
| 17:20 a 17:45 | README del repo, slides y entrega | Entregado **antes** del límite |
| 17:45 a pitch | **Ensayar el pitch 3 veces con cronómetro.** Preparar respuestas a las preguntas probables | |

## Roles

- **P1, Integración IOL** (backend fuerte): MCP/OAuth, cliente, fixtures, validate/place.
- **P2, Cerebro del agente**: watchers, priorización, prompts y calidad de los mensajes.
- **P3, Producto, demo y pitch**: bot de Telegram/UX, modo demo, slides, video y **presenta**. (El que mejor habla presenta, aunque no sea el que más programó.)

## Reglas del equipo

1. **Algo que funcione a las 13:00**, aunque sea feo. Después se itera.
2. **Nada de features nuevas después de las 16:30.**
3. Si alguien está bloqueado más de 20 min → lo dice en voz alta → ayuda de otro o de un mentor.
4. Commits chicos y seguidos. La rama `main` siempre corre.
5. **La demo es el producto.** Lo que no se ve en la demo, no existe para el jurado.
6. Hoy es sábado y **el mercado está cerrado**: los precios no se mueven. Se puede leer cartera, historial y validar órdenes, pero no esperar eventos reales → modo demo con escenarios.

## Preguntas probables del jurado (preparar respuestas)

- ¿Esto no es asesoramiento financiero? → educación y opciones, no recomendaciones; disclaimer; confirmación humana; `validate_*` antes de operar; perfil de inversor.
- ¿Qué pasa si el LLM alucina un número? → los números salen de código y del MCP, el LLM solo redacta. Detección determinística.
- ¿No es spam? → anti-spam: límite diario, prioridad por impacto en $ y "Ahora no" que aprende.
- ¿Las notificaciones no hacen que la gente opere más y peor? → sí, la FCA lo midió (+8% de operaciones riesgosas). Por eso nunca notificamos para que operes: notificamos para que entiendas. Ningún watcher dispara por "oportunidad de mercado".
- ¿Los LLM no dan malos consejos financieros? → sí (PLOS ONE 2025: subieron el riesgo del portafolio). Por eso el LLM no elige activos: solo explica eventos que detecta el código.
- ¿Cómo escala? → watchers como plugins y loop por usuario; el MCP ya resuelve auth por usuario.
- ¿Por qué un principiante usaría Telegram/WhatsApp? → es donde ya está; IOL lo puede integrar a sus push nativos.
- ¿Qué métrica moverían? → % de cuentas fondeadas que hacen su primera inversión, retención a 90 días y tickets de soporte.
