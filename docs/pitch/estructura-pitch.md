# Pitch de Proa: guion

> 3:30 con demo en vivo. Los pasos de la demo están en [guion-demo.md](guion-demo.md); los argumentos, riesgos y fuentes, en [puntos-clave.md](puntos-clave.md).
> Lo que va entre comillas se dice tal cual. Regla: la demo empieza antes del minuto 1:10.

## Guion

### 0:00 · Gancho (15 s)

> "Levanten la mano los que tienen plata en una cuenta de inversión y hace más de un mes que no entran."
>
> "A ustedes ningún chat los va a ayudar, porque para usar un chat primero hay que entrar."

### 0:15 · Problema (30 s) · slide 2

> "En Argentina hay 24,6 millones de cuentas de inversión. En un mes operan un millón. Menos de 1 de cada 20."
>
> "El problema no es abrir la cuenta. Es usarla."
>
> "Y todos los asistentes que existen hoy, incluido el MCP, son reactivos: esperan que el usuario entre y pregunte. El inactivo no entra."

### 0:45 · Solución (20 s) · slide 3

> "Proa es un agente que mira tu cuenta de IOL y te escribe primero."
>
> "Tres cosas lo hacen distinto. Es proactivo: te va a buscar a WhatsApp o Telegram. Es personal: te conoce por lo que hacés, no por un formulario. Y es accionable: lo resolvés en el mismo chat, con números reales, y confirmás vos."

### 1:05 · Demo en vivo (90 s) · celular proyectado

**Parte 1: reactivar (45 s)**

> "Esta persona fondeó la cuenta y no volvió. Se viene el aguinaldo. Miren lo que le llega."

- Llega el aviso. Tocar `Simular`, después `Hacerlo`, `25%`, `Confirmar`.

> "No abrió la app. Dos toques, y esa plata dejó de estar quieta. La operación es real, en el simulador de IOL."

**Parte 2: mantener (35 s)**

> "Ahora una caída real de Google, la misma para dos personas."

- Sofi: no llega nada. Tomi: llega el aviso.

> "A Sofi, que nunca vendió en una caída, no la molestamos. A Tomi, que vende en todas, le escribimos antes de que venda."

**Cierre de la demo (10 s)**

> "La misma caída: a una no le escribimos y al otro sí. Eso es conocer al usuario."

### 2:35 · Cómo funciona (25 s) · slide 5

> "Cuándo escribir lo decide el código, con reglas sobre los datos de IOL. Claude solo redacta."
>
> "Si el texto trae un número o un activo que no estaba en los datos, se descarta. Ningún número inventado."
>
> "Personalizamos cuándo y cómo te hablamos, no qué te ofrecemos: las opciones son las mismas para todos. Proa informa, no recomienda, y nunca opera solo: siempre confirma una persona."

### 3:00 · Por qué IOL lo quiere (20 s) · slide 6

> "Para IOL son tres resultados: reactivar cuentas quietas, mantener a los que ya operan y generar más operaciones, cada una nacida de un hecho de la cuenta del cliente."
>
> "La evidencia dice que el mensaje específico funciona y el genérico no: en un experimento, el recordatorio que nombraba la meta concreta subió el ahorro 16%; el genérico, nada."
>
> "El próximo paso es un piloto con un grupo de cuentas inactivas, midiendo cuántas vuelven a operar."

### 3:20 · Cierre (10 s)

> "Para reactivar a alguien que no entra, no podés esperarlo adentro. Proa va a donde está, le habla de su plata y le deja resolverlo en dos toques."

## Si dan menos tiempo

| Tiempo | Qué se saca |
|---|---|
| 3:00 | La evidencia y el piloto (quedan para preguntas) |
| 2:00 | Además, la parte 2 de la demo se cuenta en una frase mostrando el panel |

Lo que nunca se saca: el gancho, la parte 1 de la demo y el cierre.

## Slides (6)

| # | Slide | Contenido |
|---|---|---|
| 1 | Título | Proa: el agente de IOL que te escribe primero |
| 2 | Problema | "Menos de 1 de cada 20 cuentas opera en un mes" (BYMA, mayo 2026) |
| 3 | Solución | Proactivo · Personal · Accionable y confiable |
| 4 | Demo | Sin slide: celular proyectado |
| 5 | Cómo funciona | Código detecta, Claude redacta, validación, confirma un humano |
| 6 | Impacto | Reactivar · Mantener · Más operaciones, con sus métricas, y el piloto |

## Preguntas probables

| Pregunta | Respuesta corta |
|---|---|
| "Al que ya está dormido, ¿cómo le llegan?" | A los nuevos se los vincula al abrir la cuenta. A los ya dormidos, IOL abre la conversación con una plantilla de WhatsApp. Eso es próximo paso |
| "¿No es spam?" | Hay un límite diario según el perfil, el "Ahora no" pide el motivo y silencia, y al que no necesita nada no se le escribe: lo vieron con Sofi |
| "¿Esto no es asesoramiento?" | La CNV define asesoramiento como una recomendación personalizada. Por eso las opciones y las listas son iguales para todos, el código bloquea frases como "te conviene" y siempre confirma el usuario. No es un dictamen legal: lo tiene que revisar cumplimiento de IOL (`docs/research/cumplimiento.md`) |
| "Los push de brokers aumentan las operaciones riesgosas" | Es cierto (FCA 2024). Por eso cada aviso nace de un hecho de la cuenta y el umbral depende del perfil |
| "¿Cómo definen inactivo?" | Contra el ritmo de cada usuario, no un plazo fijo. La regla está definida y respaldada (Holtrop y Wieringa 2023); todavía no está implementada |
| "¿Por qué reglas y no un modelo?" | Es auditable y se explica en una línea. Reglas simples igualaron a modelos complejos para detectar inactividad (Artinger et al. 2018) |
| "¿Tienen resultados?" | No: son hipótesis. Proponemos medirlas en un piloto |

## Qué no decir

- "El 95% de las cuentas está dormida": la cifra es nuestra y no operar no es estar dormida.
- "Proa nunca empuja a operar": el objetivo incluye más operaciones.
- "A cada uno le ofrece opciones distintas": ya no es así; cambia cuándo y cómo se le escribe.
- Cifras de impacto propias: no hay datos de usuarios reales.
- Que el bache por ritmo propio, las noticias o WhatsApp ya funcionan: son próximos pasos.

## Confirmar antes de salir

- [ ] Duración exacta del pitch y si hay preguntas.
- [ ] Está deployado (URL en el `README.md`): tenerla a mano y decirla, es el 20% de la nota.
- [ ] Mirar `/health` del deploy: si informa el MCP autorizado, decir que `Explicame más` consulta las tools de IOL en vivo; si no, no decirlo.
- [ ] El aviso de aguinaldo ya está en `main`: ensayarlo en el celular real. Si falla, cambiar "Se viene el aguinaldo" por "No va a abrir la app".
- [ ] Quién habla en cada bloque y quién maneja el panel.
