# Cómo ganar la HackaIOL (1 día, 8 h, IA + MCP de IOL)

> Investigación rápida, 12/12/2026. Hay consejos de jueces, ganadores de hackatones de IA y fuentes sobre IOL/CS ITBA. Las URLs van inline.

## Las 10 reglas (en orden de importancia)

1. **Una sola frase de identidad antes de escribir código.** Algo como "X ayuda a [usuario IOL] a [resultado] usando el MCP de IOL". Tiene que ser una frase que un juez le pueda repetir a otro. Cualquier decisión de alcance se contrasta con ella. ([dev.to, notas de un año como juez](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l))
2. **Un solo camino completo de punta a punta y demostrar solo ese.** Lo que no está terminado se menciona en una oración. Un alcance chico bien resuelto se lee como buen criterio, y un proyecto ambicioso a medio hacer resta puntos. (misma fuente)
3. **La demo decide, no el código.** Un proyecto fuerte con una demo confusa pierde contra uno más simple que el jurado entiende. ([JetBrains, notas desde la mesa del jurado](https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/))
4. **Usar el MCP de IOL a fondo y que se vea.** El sponsor es el jurado implícito. Si la app funcionaría igual sin IOL, no gana.
5. **Mostrar valor de negocio para el broker**, con la métrica que IOL movería: activación, retención, AUM, menos tickets de soporte. Un solo número creíble pesa más que un "TAM" inflado.
6. **Pensar en compliance desde el diseño.** IOL dice textual que su MCP "no constituye asesoramiento" y que "ninguna orden será enviada al mercado de forma automática por la IA" ([invertironline.com/mcp](https://www.invertironline.com/mcp)). La app tiene que tener un humano que confirme, disclaimers y modo solo lectura por defecto.
7. **Planificar 30–45 min antes de codear.** Un PRD corto, un backlog de tickets y trabajo en paralelo. El equipo que ganó la Claude Build Day (12 h) armó PRD y ~50 tickets antes de arrancar ([claude.com](https://claude.com/blog/meet-the-winners-of-our-claude-opus-4-8-build-day-hackathon)). Un equipo ganador en Madrid quedó último las primeras 2 h porque dividió el trabajo en serie y siempre había alguien esperando (hackathon "Close the Books", Talky Labs; vía búsqueda web, sin URL directa).
8. **Code freeze 90 min antes del pitch.** Después solo se arreglan bugs, se graba el video de respaldo y se ensaya. Los equipos suelen poner 95% en construir y 5% en el pitch, y eso hay que invertirlo hacia el final ([getpushtoprod](https://getpushtoprod.substack.com/p/how-to-win-hackathons)).
9. **Usar a los mentores y a la gente de IOL.** Preguntarles temprano "¿qué problema les gustaría resolver?" y volver a mostrarles el avance. Así saben qué cosas puntúan alto para el jurado y llegan a la final conociendo el proyecto.
10. **Tener la respuesta honesta a "qué se rompe primero".** Nombrar una debilidad conocida subió puntajes más de lo que costó ([dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)).

## Criterios típicos y cómo puntuar en cada uno

Los criterios de HackaIOL no se publicaron. En general cada evento define los suyos, en escala 1–5 y con pesos parecidos ([Okta/Devpost](https://devforum.okta.com/t/what-are-the-judging-criteria-for-the-hackathon/15842), [Unstop](https://unstop.com/blog/how-to-judge-a-hackathon)). Conviene preguntárselos a la organización a primera hora.

| Criterio | Cómo sumar puntos |
|---|---|
| **Impacto / utilidad** | Un usuario concreto ("inversor que deposita y deja la plata quieta") y un dolor validado. En lo posible, preguntar a 2–3 personas en el lugar si les pasa. |
| **Complejidad técnica** | Un agente que encadena varias tools del MCP (cartera, cotizaciones, opciones, movimientos) y razona entre llamadas. Mostrar trazas de razonamiento o de tool calls, porque la observabilidad y la trazabilidad fueron lo que distinguió a los ganadores en [Great Agent Hack 2025](https://www.holisticai.com/blog/what-we-learned-from-the-great-agent-hack-2025). |
| **Uso de la tecnología del sponsor** | Usar más de una tool del MCP, con datos reales de una cuenta y no mocks. Respetar los modos de permiso (solo lectura / completo). |
| **Creatividad** | Evitar "chat con tu cartera" a secas, porque eso ya lo hace el MCP con Claude o ChatGPT. Hay que sumar algo que el chat solo no da: proactividad, alertas, simulación, visualización, educación o algo social. |
| **Presentación / demo** | Ver la sección siguiente. Es donde más se diferencian los equipos. |
| **Viabilidad** | Explicar cómo IOL lo lanzaría la semana que viene: costo por usuario (modelo chico para lo simple, grande para razonar, igual que hicieron los ganadores de [Sim Francisco](https://claude.com/blog/meet-the-winners-of-our-claude-opus-4-8-build-day-hackathon) que bajaron el costo de 10 a 100 veces), riesgos y compliance. |

La lectura de los jueces: las rúbricas "se comprimen" y casi todos terminan en la media. Lo que separa a los ganadores es lo que la rúbrica no nombra, es decir claridad, alcance y honestidad ([dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)).

## Demo y pitch

### Estructura para 3–5 min (adaptada de [Reskilll](https://blogs.reskilll.com/hackathon-demo-presentation-tips-pitch-3-minutes-win-2026/))

| Tiempo | Bloque | Contenido |
|---|---|---|
| 0:00–0:20 | **Gancho** | Arrancar diciendo qué es y para quién, sin contexto previo. Por ejemplo: "X convierte la plata quieta en tu cuenta IOL en un plan, en 30 segundos". Sumar un dato duro. |
| 0:20–0:45 | **Problema** | Una persona concreta y su dolor, más el dato del lado del broker (por ejemplo, el % de cuentas con saldo sin invertir). |
| 0:45–3:00 | **Demo en vivo** | Un solo flujo: input, agente llamando al MCP de IOL (mostrar las tool calls) y resultado. Acá va el momento wow. |
| 3:00–3:40 | **Por qué IOL** | Métrica de negocio (activación/AUM/retención) y compliance (confirmación humana, sin órdenes automáticas). |
| 3:40–4:10 | **Tech + próximo paso** | Stack en una línea, qué se rompe primero, qué harían con 2 semanas más. |
| 4:10–4:30 | **Cierre** | Repetir la frase de identidad, decir el nombre del equipo y callarse. No terminar con "¿preguntas?". |

### Vivo vs. video
- **Demo en vivo siempre**, con datos reales. Una persona maneja la compu y otra narra.
- **Plan B obligatorio:** un video de 60–90 s del flujo funcionando, grabado después del code freeze, más capturas de pantalla. Si falla el wifi o el MCP, se pasa al video sin pedir perdón y se sigue ([dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l), [Reskilll](https://blogs.reskilll.com/hackathon-demo-presentation-tips-pitch-3-minutes-win-2026/)).
- Dejar respuestas del LLM cacheadas para el flujo de la demo, por si la API anda lenta. Tener la sesión de IOL ya logueada y el 2FA resuelto.

### El "momento wow"
- Es un único instante que el jurado va a recordar ([musichackspace](https://musichackspace.org/blog/hackathon-presentation-tips)). Ideas: el agente detecta algo real en la cartera de un juez voluntario (o la del equipo), como concentración, vencimiento de una opción o saldo ocioso, y propone una acción que queda esperando confirmación. O una pregunta en lenguaje natural que dispara 4–5 tool calls visibles en pantalla y termina en un gráfico.
- La regla es que sea visible, que pase en menos de 10 s y que use datos reales de IOL.

### Lo que los jueces odian
- Arrancar con contexto o con slides antes de decir qué es el producto.
- Abrir el editor o la terminal, o hablar del stack durante la demo.
- Mostrar features a medias, decir "normalmente anda" o pasarse del tiempo (dejan de escuchar).
- Llenar la presentación de slides, o pulir tanto la UI que el backend parezca de cartón ([dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)).
- Un proyecto que no tiene que ver con el tema o el sponsor. "Los hacks que no encajan con el tema probablemente no ganen" ([Agora](https://www.agora.io/en/blog/how-to-win-a-hackathon-before-it-even-starts/)).
- Para fintech en particular: que la IA "recomiende comprar X". Suena a asesoramiento no habilitado y le genera riesgo regulatorio al sponsor.

## Plan hora por hora (11:00–19:00)

| Hora | Qué | Entregable |
|---|---|---|
| 11:00–11:30 | Kickoff. Preguntar los criterios de evaluación, el formato y la duración del pitch. Conectar el MCP de IOL y listar sus tools. | Lista de tools del MCP funcionando |
| 11:30–12:00 | Elegir la idea (máx. 20 min de debate) y hablar con mentores o gente de IOL. Escribir la frase de identidad y el flujo de demo **antes** de construir. | Frase + guion de demo de 5 pasos |
| 12:00–12:15 | Mini-PRD, tickets e interfaces entre las partes (contratos JSON). | Backlog que permita trabajar en paralelo |
| 12:15–14:30 | **Build 1:** el camino feo de punta a punta (MCP → agente → UI). | Flujo completo andando, aunque sea crudo |
| 14:30–15:00 | Checkpoint: probar la demo completa. Recortar lo que no llega. Mostrar el avance a un mentor. | Decidir qué se corta |
| 15:00–17:00 | **Build 2:** momento wow, pulir la UI del flujo, trazas visibles. En paralelo, la persona de pitch arma slides y números. | Wow funcionando |
| 17:00–17:30 | Solo bug fixes en el flujo de la demo. Deploy. | URL estable |
| **17:30** | **CODE FREEZE** | |
| 17:30–17:50 | Grabar el video de respaldo y sacar capturas. README y repo/Devpost si lo piden. | Video + submission |
| 17:50–18:40 | Ensayar el pitch 4–5 veces con cronómetro, una vez frente a un mentor. Preparar respuestas a preguntas difíciles. | Pitch clavado en tiempo |
| 18:40–19:00 | Buffer. Cargar batería, abrir pestañas, cerrar notificaciones. | Listo |

Comer en la compu. Si a las 14:30 no hay flujo de punta a punta, recortar el alcance a la mitad sin dudarlo.

## Roles para 3 personas

- **A: Agente/backend (MCP + LLM).** Conexión al MCP de IOL, orquestación de tools, prompts, guardrails y cacheo para la demo. Es dueño de la pregunta "qué se rompe primero".
- **B: Frontend/demo.** La UI del único flujo, el momento wow y la visualización de tool calls y trazas. Es quien maneja la compu en la demo.
- **C: Producto + pitch + integración.** Valida el problema con mentores, IOL y otros participantes, consigue el dato de negocio, arma slides (máx. 5–6), guion y video de respaldo, y hace QA del flujo cada hora. Es quien narra el pitch. Pasado el mediodía también ayuda a codear.
- Regla: no puede haber nadie esperando a otro. Se definen contratos (JSON) a las 12:15 y cada uno trabaja con mocks hasta integrar. Cada persona puede usar su propia sesión de Claude Code con contexto acotado a su parte, como hizo el ganador de Opus 4.7 que trabajó con 4 sesiones separadas ([claude.com](https://claude.com/resources/articles/meet-the-winners-of-built-with-opus-4-7-claude-code-hackathon)).

## Específico para el sponsor: cómo impresionar a un broker

**Qué ofrece el MCP de IOL** ([invertironline.com/mcp](https://www.invertironline.com/mcp), [Mercado](https://mercado.com.ar/tecnologia/iol-inversiones-presento-su-mcp-para-conectar-cuentas-con-asistentes-de-inteligencia-artificial)): saldos, posiciones, movimientos, cotizaciones, análisis de cartera (concentración, volatilidad), métricas de opciones y volatilidad implícita, contexto de mercado y chequeos previos a operar (fondos disponibles, plazos de liquidación). Tiene modo solo lectura y modo completo, revocable. Es el primer MCP oficial de un broker argentino. Según Pablo Fernández (AI Engineer de IOL), el objetivo es que "operar e interactuar con la plataforma sea más simple, ágil y directo". Si Pablo o su equipo están en el jurado, vale la pena hablarles en esos términos.

**Las métricas que le importan a un broker, y cómo tocarlas:**
- **Activación:** usuarios que abren la cuenta y nunca invierten o dejan la plata quieta. Sirve un onboarding conversacional o un "primer plan" a partir del perfil y el saldo real.
- **Retención y engagement:** un resumen semanal proactivo de la cartera, alertas (vencimientos, opciones, concentración) o explicaciones de por qué se movió la cartera hoy.
- **AUM / cross-sell:** detectar saldo ocioso en pesos o dólares y mostrar alternativas del catálogo IOL (FCI, cauciones, bonos, CEDEARs) en formato educativo, sin recomendar.
- **Menos soporte:** responder dudas operativas (liquidación, comisiones, fondos disponibles) con datos reales de la cuenta.
- **Compliance-aware como feature:** confirmación humana antes de cualquier acción, disclaimers, log auditable de lo que hizo el agente, solo lectura por defecto y nunca credenciales en el LLM. Hay que mostrarlo en la demo, no solo nombrarlo. Para un broker regulado (CNV) esto suma, no resta.
- **Cerrar con un número**, por ejemplo: "si el X% de las cuentas con saldo ocioso invierte, son $Y de AUM". Aclarar que es una estimación.
- **Evitar:** bots que hacen trading autónomo, "predicción de precios con IA" y recomendaciones personalizadas de compra/venta. Choca con la política del propio MCP.

## Hackatones anteriores de CS ITBA

- **HackITBA 2022** (1ª edición, 1–3 de abril, 36 h, híbrido, 25 equipos de 3). Categorías: Ciberseguridad y Privacidad, Productividad y Automatización, **Inclusión Financiera**. El jurado tenía gente de ITBA, Auth0, Meta, Exactly Finance, Newtopia VC y otros. Criterios no publicados. ([economis](https://economis.com.ar/alumnos-del-itba-lanzan-una-nueva-hackathon-hackit-ba/))
- **HackITBA 2026** (27–29 de marzo): unas 200 personas y 40 mentores, con categorías por vertical (por ejemplo "Marketing & Growth"). **IOL Inversiones participó** y un integrante de IOL contó que se acercó a la empresa en la HackITBA anterior. Ganadores y criterios: **no encontrado** (los posts de LinkedIn no se pudieron abrir). ([hackitba.com.ar](https://www.hackitba.com.ar/), [LinkedIn](https://ar.linkedin.com/in/geronimoasin))
- **QuantumJam 2025** (CS ITBA + IBM Quantum, Qiskit Fall Fest, **7 h**). Ganó un equipo de UdeSA con QKD BB84 y E91, modelos de ruido realistas, ataque man-in-the-middle simulado, post-procesamiento completo y visualizaciones de QBER. Destacaron su "análisis integral y realista": profundidad técnica, realismo y visualización, todo en 7 h. ([Diario de Cuyo](https://www.diariodecuyo.com.ar/argentina/juan-andres-quiroga-un-sanjuanino-en-el-equipo-ganador-de-la-primera-competencia-de-computacion-cuantica-en-argentina-1799267.html))
- **HackaIOL**: no se encontró información pública del evento (ni criterios ni jurado).
- Patrón que se repite en CS ITBA: jurados con empresas y VCs, categorías de impacto, y "fintech / inclusión financiera" presente desde la primera edición. Lo que premiaron en QuantumJam fue rigor y realismo más que alcance.

## Lecciones de ganadores de hackatones de IA (2025–2026)

- Usar Claude para elegir herramientas y comparar enfoques, no solo para escribir código. Cuestionar el primer enfoque: el equipo de Sim Francisco bajó el costo 10–100x agrupando con clustering ([claude.com](https://claude.com/blog/meet-the-winners-of-our-claude-opus-4-8-build-day-hackathon)).
- Usar agentes verificadores independientes para chequear los outputs (Tekton, Sim Francisco). En fintech, esto puede ser un verificador que contrasta los números del LLM contra los datos del MCP.
- Una guía clara importa más que una IA poderosa, y hay que validar el dolor del usuario antes de confiar en la IA ([ganadora Kaggle/Google AI Agents](https://www.producthunt.com/p/general/i-won-google-kaggle-ai-agents-hackathon-some-takeaway-s-i-wanted-to-share)).
- Contraejemplo: alguien no ganó en Opus 4.7 porque Claude Code siguió al pie de la letra recomendaciones de investigación externa y no llegó a tener una demo que funcionara ([humaninference](https://humaninference.substack.com/p/why-i-didnt-win-the-opus-47-hackathon)). La conclusión es tener algo andando temprano.
