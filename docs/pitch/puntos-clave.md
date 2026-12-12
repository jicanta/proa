# Proa: puntos clave

> Resumen para presentar y vender el proyecto. Guion con tiempos en [estructura-pitch.md](estructura-pitch.md).

## En una frase

"Para reactivar a alguien que no entra, no podés esperarlo adentro. Proa va a donde está, le habla de su plata y le deja resolverlo en dos toques."

## El problema

- En Argentina hay 24,6 M de cuentas de inversión y solo ~1,09 M operan en un mes: menos de 1 de cada 20 (BYMA, mayo 2026). No decir "95% dormidas".
- El problema no es abrir la cuenta, es usarla.
- Los asistentes actuales (MCP de IOL, Bull IA) son reactivos: necesitan que el usuario entre y pregunte. El inactivo no entra.

## Objetivos

| Objetivo | Cómo lo ataca Proa |
|---|---|
| **Reactivar** a los inactivos | Aviso de plata parada: el saldo quieto pasa a estar invertido |
| **Mantener** a los activos | Antipánico: acompaña en la caída para que el usuario no se vaya |
| **Más operaciones** | Anti-euforia y rotación: cada aviso termina en una operación lista para confirmar |

## Los tres puntos clave

**1. Proactivo: va a buscar al usuario.**
Le escribe por WhatsApp o Telegram, que ya mira todos los días. Un push también llega afuera de la app, pero es genérico y obliga a abrirla.

**2. Personal: lo conoce por lo que hace.**
El perfil sale del historial de operaciones, no de un formulario (el comportamiento pesa 70%). Según el usuario cambia si se le escribe, cuándo, con qué tono y a qué nivel. Las opciones y los activos nombrados son los mismos para todos, para no cruzar a asesoramiento. El perfil es visible y el usuario puede corregirlo.

**3. Accionable y confiable: se resuelve en el chat, con números reales.**
- Explicar, simular con costos reales y confirmar sin abrir la app.
- La detección es código; Claude solo redacta. Si el texto trae un número o un activo que no estaba en los datos, se rechaza.
- El agente nunca opera solo: siempre confirma un humano.

## Cuándo avisa y por qué

Regla general: Proa escribe solo cuando un hecho de la cuenta cruza un umbral, y ese umbral depende del perfil del usuario. Todo se decide en código; el LLM no elige cuándo escribir.

| Aviso | Qué lo dispara | Qué cambia según el usuario |
|---|---|---|
| **Plata parada** | Saldo en pesos de al menos max(2% de la cuenta, $15.000), quieto 3 días hábiles. Aviso suave: desde $1.000, quieto 7 días | El umbral escala con el tamaño de su cuenta. No cuenta el efectivo que reservó a propósito |
| **Caída (antipánico)** | Una posición suya cae en hasta 5 días más que su umbral | Umbral entre −5% (nervioso) y −15% (holder), escalado por la volatilidad del activo. También cambian el tono y qué parte de su historia se le muestra. Las opciones son las mismas para todos |
| **Suba (anti-euforia)** | Una posición suya gana 15% o más desde su precio de compra y no perdió peso en la cartera | Nada: la lista de categorías para rotar es general e igual para todos, con activos solo de ejemplo |
| **Calendario** | Aguinaldo (desde 7 días antes), cierre de trimestre, elecciones, resultados y cobros de activos que tiene | Usa el saldo y las posiciones de su cuenta; resultados y cobros solo si tiene ese activo |

**Cuánto y en qué orden**
- Límite diario según el perfil: 2 avisos para el cauto, 3 de base, 5 para el que opera seguido.
- Si hay varios, va primero el más urgente y de mayor impacto en pesos.
- "Ahora no" pide el motivo y silencia ese aviso entre 3 días y un año según la respuesta. Cada respuesta ajusta el perfil.

**Eventos externos que afectan a la cartera**

| Evento externo | Cómo entra hoy | Próximo paso |
|---|---|---|
| Movimiento de precios del mercado | Solo si afecta a un activo que el usuario tiene: dispara caída o suba | Día extremo (MERVAL o S&P 500 −5%): sin límite diario |
| Inflación y tasas | La inflación mensual calcula cuánto pierde la plata parada; la tasa de caución del día, cuánto ganaría | Fondos money market como alternativa |
| Noticias (por qué cayó) | No implementado | Búsqueda web con link a la fuente obligatorio |
| Calendario: aguinaldo, cierre de trimestre, elecciones, resultados y cobros | Implementado. El aguinaldo está verificado contra el simulador; el resto tiene tests | Bonus (se le pregunta la fecha al usuario) |

Criterio común: un evento externo solo genera aviso si toca la cartera de ese usuario. Proa no manda noticias de mercado generales.

## Resultados esperados

Son hipótesis a medir en un piloto; todavía no hay datos de usuarios reales.

| Resultado | Métrica |
|---|---|
| Reactivación | % de cuentas en bache que vuelven a operar tras un aviso; días de bache antes y después |
| Menos plata ociosa | $ parados que pasan a estar invertidos |
| Retención | % de usuarios que no venden en pánico tras un aviso de caída |
| Más operaciones | Operaciones originadas en un aviso de Proa, por usuario y por mes |
| Calidad del aviso | % de avisos con respuesta; % de "Ahora no" e ignorados |

## Evidencia para la presentación

Una cifra por slide. Detalle y URLs en [papers-y-evidencia.md](../research/papers-y-evidencia.md).

| Slide | Dato | Fuente | Cómo decirlo |
|---|---|---|---|
| Problema | 24,6 M de cuentas, ~1,09 M operan en un mes | BYMA, mayo 2026 | "Menos de 1 de cada 20 cuentas opera en un mes" |
| Personal | El recordatorio que nombra la meta concreta subió el ahorro 16%; el genérico no tuvo efecto | Karlan et al. 2016 | Es sobre ahorro bancario, no inversiones: "lo específico funciona, lo genérico no" |
| Reactivar | El efectivo ocioso bajó de 22% a 1% del portafolio; ganaron más los menos experimentados | Rossi y Utkus | Es un robo-advisor que administra la cartera, no un aviso: decir "con asesoramiento automatizado" |
| Cómo funciona | Medir la inactividad contra el ritmo de cada cliente rinde mejor cuando los clientes son muy distintos | Holtrop y Wieringa 2023 | Sin cifras: las del experimento no están verificadas |

**Solo para preguntas**
- "¿Por qué una regla simple y no un modelo?": la regla fija de inactividad igualó o superó a random forest y a modelos estadísticos en 60 conjuntos de datos (Artinger et al. 2018).
- "¿No es spam?": la ayuda no pedida puede bajar la adopción (Harari y Amir 2025); por eso el límite diario y el "Ahora no".
- "¿Los push no hacen daño?": sí, subieron 8% las operaciones riesgosas (FCA 2024). Reconocerlo y responder con los guardrails.

**No usar**
- Barber y Odean 2000 (los que más operan ganan menos): contradice el objetivo de "más operaciones".
- Chen et al. 2025 (80-90% prefiere lo proactivo), efecto avestruz (9,5% menos ingresos a la cuenta), cifras de Holtrop y Wieringa: sin verificar en la fuente primaria.
- BCRA-CAF 2017 (puesto 37 de 39): es de 2017 y sostiene el foco viejo en el principiante.

## Riesgos y mitigación

| Riesgo | Mitigación | Estado |
|---|---|---|
| **Saturación**: el usuario lo siente spam y silencia el canal | Límite diario según perfil, "Ahora no" con motivo, retroceso si ignora | Implementado en parte |
| **Regulatorio**: que se lea como asesoramiento (CNV), sobre todo al nombrar activos | Mismas opciones y listas para todos, bloqueo en código de frases de recomendación, aviso legal con aceptación al empezar, confirmación humana. Detalle en `docs/research/cumplimiento.md` | Implementado; no es un dictamen, lo revisa cumplimiento de IOL |
| **Conducta**: empujar más operaciones puede perjudicar al usuario (FCA 2024: los push de brokers subieron 8% las operaciones riesgosas) | Cada operación nace de un hecho de su cuenta, con costos a la vista y umbral según perfil | Diseño; falta medirlo |
| **Alcance**: al usuario ya dormido que nunca vinculó el chat no se le llega | Vinculación al abrir la cuenta; para los dormidos, plantilla de WhatsApp enviada por IOL | Roadmap; depende de IOL y Meta |
| **Privacidad**: datos de la cuenta pasan por el LLM y por el canal de mensajería | Enviar el mínimo necesario; despliegue y acuerdos de datos a cargo de IOL | A definir con IOL |
| **Error del LLM** | Números calculados en código y validación del texto antes de enviar | Implementado |
| **Validación**: solo se probó en el simulador con personas demo | Piloto con un grupo chico de usuarios reales y las métricas de arriba | Próximo paso |

## Estado real

- **Funciona hoy**: plata parada, antipánico, anti-euforia, avisos de calendario (aguinaldo incluido), perfil por historial, redactor validado, operaciones ejecutadas en el simulador, bot de Telegram, panel de operador y vista de impacto. Está deployado.
- **Próximos pasos**: medir el bache según el ritmo de cada usuario (regla definida en `AGENTS.md` §2.8, con respaldo en `docs/research/papers-y-evidencia.md` §7), mensaje "mientras no mirabas", noticias con fuente, WhatsApp.
