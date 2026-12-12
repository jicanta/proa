# Bases de HackaIOL (extraídas del sitio)

Fuente: https://csitba-hackaiol.firebaseapp.com/ (SPA: lo sacamos del bundle JS el 12/12 a las 9:50)

## Lo confirmado

- **Nombre**: HackaIOL, la hackathon de IA de ITBA e IOL Inversiones
- **Organiza**: Computer Society ITBA (sub rama académica de IEEE Computer Society, la misma que hace hackITBA y QuantumJam)
- **Sponsor**: IOL Inversiones
- **Fecha**: sábado 12 de diciembre de 2026, de **11 a 19 h**, presencial en CABA (la dirección llega por mail a los aceptados)
- **Consigna**: "Tenés un día y un equipo de 3 para construir algo con **IA** sobre el **MCP de IOL**, el servidor que conecta una cuenta de IOL con Claude, ChatGPT, Gemini, Grok, OpenCode y otros asistentes."
- **Equipos**: de 3 personas, sin inscripciones individuales
- **Puntualidad**: "No vamos a aceptar participantes que lleguen después de la hora acordada."
- **Perks**: comida todo el día, **mentores** ("te acompañan durante todo el día y conocen tu proyecto"), **premios** ("para los mejores proyectos") y un after al cierre
- **Acreditación**: por QR (llegó por mail)

## "Ideas para arrancar" que propone el sitio

Esto muestra qué tiene en la cabeza el sponsor. Todas son **reactivas o de análisis**, ninguna proactiva:

1. **Resumen de cartera**: agrupa los movimientos del mes y muestra la cartera por sector, moneda y tipo de activo.
2. **Análisis de opciones**: compara volatilidad implícita, griegas y vencimientos de los activos en cartera.
3. **Simulador de renta fija**: calcula cuánto rinde un monto en bonos o letras y explica cada pago.
4. **Salidas automáticas**: sugiere stop loss y take profit según el historial de precios de cada posición.

El demo del hero del sitio es: *"Usando el MCP de IOL, colocá un Take Profit en ASML al 12%"* → *"Listo. Dejé un Take Profit en ASML al 12% sobre tu precio de compra."*

**Lectura estratégica**: muchos equipos van a hacer variantes de esas 4 ideas, y casi todos van a terminar en "un chat más". Diferenciarse = (a) **proactividad** (el agente inicia), (b) **público principiante** (el negocio de IOL es activar y retener clientes nuevos) y (c) **usar muchas tools del MCP** de forma inteligente. Podemos incorporar las 4 ideas como "watchers" del agente proactivo (ver [ideas/idea-principal.md](../ideas/idea-principal.md)).

## Lo que NO está publicado: preguntarlo apenas lleguemos

- [ ] **Criterios de evaluación** y su peso
- [ ] **Quién es el jurado** (¿gente de IOL? ¿producto, tecnología, compliance?)
- [ ] **Duración del pitch** y si hay preguntas
- [ ] **Hora límite de entrega** y **qué se entrega** (¿repo? ¿video? ¿slides? ¿formulario?)
- [ ] ¿Hay **cuentas de prueba / sandbox** de IOL con saldo? ¿O usamos las nuestras?
- [ ] ¿Hay rate limits en el MCP? ¿Créditos de LLM (Anthropic/OpenAI)?
- [ ] ¿Se puede usar código o boilerplate hecho antes del evento?
- [ ] ¿Qué premios hay?
- [ ] A los mentores de IOL: **¿qué problema de negocio les duele más?** (activación de cuentas nuevas, cuentas fondeadas que nunca invierten, churn, tickets de soporte...). Después lo usamos en el pitch.
