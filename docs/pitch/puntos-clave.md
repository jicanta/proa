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
El perfil sale del historial de operaciones, no de un formulario (el comportamiento pesa 70%). El mismo evento genera mensajes y opciones distintos para cada persona. El perfil es visible y el usuario puede corregirlo.

**3. Accionable y confiable: se resuelve en el chat, con números reales.**
- Explicar, simular con costos reales y confirmar sin abrir la app.
- La detección es código; Claude solo redacta. Si el texto trae un número o un activo que no estaba en los datos, se rechaza.
- El agente nunca opera solo: siempre confirma un humano.

## Cuándo avisa y por qué

Regla general: Proa escribe solo cuando un hecho de la cuenta cruza un umbral, y ese umbral depende del perfil del usuario. Todo se decide en código; el LLM no elige cuándo escribir.

| Aviso | Qué lo dispara | Qué cambia según el usuario |
|---|---|---|
| **Plata parada** | Saldo en pesos de al menos max(2% de la cuenta, $15.000), quieto 3 días hábiles. Aviso suave: desde $1.000, quieto 7 días | El umbral escala con el tamaño de su cuenta. El orden de las opciones sigue su preferencia de liquidez. No cuenta el efectivo que reservó a propósito |
| **Caída (antipánico)** | Una posición suya cae en hasta 5 días más que su umbral | Umbral entre −5% (nervioso) y −15% (holder), escalado por la volatilidad del activo. Las opciones también cambian: al holder "mantener" y "comprar más"; al nervioso "proteger" y "vender una parte" |
| **Suba (anti-euforia)** | Una posición suya gana 15% o más desde su precio de compra y no perdió peso en la cartera | Los destinos de rotación se eligen según su perfil y lo que le falta en la cartera |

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
| Calendario: aguinaldo, bonus, balances, cobros de bonos y dividendos | No implementado | Avisar cuando entra plata nueva o reporta una empresa que tiene |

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

Evidencia externa que respalda la hipótesis (no es una promesa): recordatorios que nombran la meta concreta subieron el ahorro 16% (Karlan et al. 2016); con asesoramiento, el efectivo ocioso bajó de 22% a 1% (Rossi & Utkus).

## Riesgos y mitigación

| Riesgo | Mitigación | Estado |
|---|---|---|
| **Saturación**: el usuario lo siente spam y silencia el canal | Límite diario según perfil, "Ahora no" con motivo, retroceso si ignora | Implementado en parte |
| **Regulatorio**: que se lea como asesoramiento (CNV), sobre todo al nombrar activos | Opciones y no recomendaciones, universo curado de activos, disclaimer, confirmación humana | A validar con IOL |
| **Conducta**: empujar más operaciones puede perjudicar al usuario (FCA 2024: los push de brokers subieron 8% las operaciones riesgosas) | Cada operación nace de un hecho de su cuenta, con costos a la vista y umbral según perfil | Diseño; falta medirlo |
| **Alcance**: al usuario ya dormido que nunca vinculó el chat no se le llega | Vinculación al abrir la cuenta; para los dormidos, plantilla de WhatsApp enviada por IOL | Roadmap; depende de IOL y Meta |
| **Privacidad**: datos de la cuenta pasan por el LLM y por el canal de mensajería | Enviar el mínimo necesario; despliegue y acuerdos de datos a cargo de IOL | A definir con IOL |
| **Error del LLM** | Números calculados en código y validación del texto antes de enviar | Implementado |
| **Validación**: solo se probó en el simulador con personas demo | Piloto con un grupo chico de usuarios reales y las métricas de arriba | Próximo paso |

## Estado real

- **Funciona hoy**: plata parada, antipánico, anti-euforia, perfil por historial, redactor validado, operaciones ejecutadas en el simulador, bot de Telegram, panel de operador y vista de impacto.
- **Próximos pasos**: medir el bache según el ritmo de cada usuario, mensaje "mientras no mirabas", momentos de calendario (aguinaldo, bonus), WhatsApp.
