# Otras ideas (alternativas y add-ons)

Scoring rápido de 1 a 5: **Impacto** para el usuario/IOL · **Wow** en demo · **Factibilidad** en 6 h · **Diferenciación** frente a los otros equipos.

| Idea | Imp | Wow | Fact | Dif | Nota |
|---|---|---|---|---|---|
| ⭐ **Agente proactivo** (idea principal) | 5 | 5 | 4 | 5 | Base. Las de abajo pueden ser watchers o features |
| **Nota de voz semanal** ("tu cartera explicada como un podcast de 60 s", TTS por Telegram/WhatsApp) | 4 | 5 | 4 | 5 | **Add-on ideal**: barato y muy memorable en demo |
| **Onboarding conversacional**: de cero a primera inversión en 5 min (perfil de inversor → caución/FCI → confirmar) | 5 | 4 | 4 | 3 | Ataca la activación. Puede ser el "día 0" del agente |
| **"¿Qué hubiera pasado si...?"** Simulador con historia real (`get_price_history`): "si en vez de dejar los pesos quietos hubieras hecho caución/CEDEAR..." | 4 | 4 | 5 | 3 | Buen contenido para el mensaje del watcher 1 |
| **Calendario de cobros** (dividendos + cupones + amortizaciones de toda la cartera) exportable a Google Calendar | 3 | 3 | 4 | 3 | Watcher 2 extendido |
| **Explicador de movimientos** (estado de cuenta en criollo: "¿qué es este débito de derechos de mercado?") | 4 | 3 | 5 | 3 | Reduce tickets de soporte |
| **Escudo antipánico**: antes de que el usuario venda en una caída, el agente le muestra contexto histórico y le pide 1 confirmación más (fricción positiva) | 4 | 4 | 3 | 5 | Mismo espíritu que el watcher 3. Fuerte en evidencia de finanzas conductuales |
| **Modo familia/pareja**: el agente le explica a un tercero (ej. a tus viejos) qué tienen | 3 | 3 | 3 | 4 | Nicho |
| **Misiones/gamificación** con paper trading sobre datos reales | 3 | 3 | 3 | 2 | Muchos lo hacen; riesgo de "casino" |
| **Analista de opciones** (griegas, VI) | 2 | 3 | 4 | 1 | Es idea del sitio, para usuarios avanzados. Fuera de nuestro público |
| **Detector de comisiones/costos** (`validate_order` antes de cada orden: "esta compra chica te cuesta 1,8% en comisiones, juntá más") | 4 | 3 | 5 | 4 | Watcher fácil y muy pro-cliente; le da credibilidad ética |

## Recomendación

**Agente proactivo + nota de voz semanal + escudo antipánico.** Son 3 "momentos" que se ven en una demo de 3 minutos, y todos usan el MCP de forma real.

## Ideas descartadas y por qué

- **Bot que opera solo / trading automático**: el riesgo regulatorio y reputacional ahuyenta a un broker. Contradice "principiante". Además, hoy el mercado está cerrado.
- **Predicción de precios con ML**: no es creíble en 6 h y es el cliché de las hackathons fintech.
- **Otro chat sobre la cartera**: el MCP ya hace eso con Claude o ChatGPT. Cero diferenciación.
