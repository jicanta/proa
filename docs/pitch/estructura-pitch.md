# Pitch (3 a 4 min + demo): guion

> Ajustar al tiempo que nos den. Regla: **demo antes del minuto 1:30.** Datos duros desde [research/](../research/).

## Guion

**0:00 · Gancho (15 s)**
> "Levanten la mano los que tienen plata en una cuenta de inversión que no tocaron en meses." / o: "¿Qué le preguntarías a tu broker si no sabés nada de inversiones? ... Nada. Ese es el problema."

**0:15 · Problema (30 s)**
- **Número grande para la slide**: en Argentina hay **24,6 millones de cuentas de inversión**, pero solo **~1,09 millones operan en un mes** (BYMA, mayo 2026). **Menos de 1 de cada 20 cuentas opera en un mes.** BYMA lo dice así: *"1 de cada 21 personas de la población económicamente activa invirtió todos los meses"*.
  - ⚠️ **No decir "el 95% está dormida".** El 95,6% es cuenta nuestra (1 − 1,09/24,6) y tiene tres problemas: (1) BYMA no define "cuenta operativa", y no operar en un mes no es estar dormida (un holder o alguien que solo tiene FCI puede no operar y estar invertido); (2) son 24,6 M de cuentas de 12,3 M de personas, ~2 por persona, y muchas son cuentas duplicadas en otros brokers; (3) el dato de operativas es un promedio mensual a fines de mayo. Fuente: https://www.byma.com.ar/newsroom/1-de-cada-2-personas-poblacion-economicamente-activa-tiene-cuenta-en-el-mercado-de-capitales (publicada el 2/7/2026).
- 12,3 M de personas (55% de la PEA) ya tienen cuenta: el problema no es abrirla, es **usarla y entenderla**.
- La plata quieta pierde: inflación de oct-2026 de **2,2% mensual / 33,1% interanual** (INDEC), y el plazo fijo paga una TNA de **16-24%**.
- IOL tiene **+2 M de inversores** y fue **el primer broker argentino con MCP**. Pero ese MCP, como Bull IA o el Mago de Mercado Pago, es **reactivo**: le sirve al que ya sabe qué preguntar.
- Argentina quedó **37 de 39 países** en capacidades financieras y **solo el 8%** respondió bien las preguntas de interés simple y compuesto (BCRA-CAF 2017).
- Evidencia de que lo proactivo funciona: recordatorios que nombran la meta concreta suben el ahorro un **16%** (Karlan et al. 2016). Con asesoramiento, el efectivo ocioso bajó de **22% a 1%**, y los menos experimentados fueron los que más ganaron (Rossi & Utkus).

**0:45 · Solución (20 s)**
> "{Nombre} es el primer agente de IOL que **te habla primero**. Mira tu cuenta, detecta lo que importa y te lo explica con tu propia plata, a tu nivel. Vos decidís."

**Diferencial a decir en la solución: reactivación** (resumen en [puntos-clave.md](puntos-clave.md))
> "Para reactivar a alguien que no entra, no podés esperarlo adentro. Proa va a donde está, le habla de su plata y le deja resolverlo en dos toques."
- El inactivo no entra a la app: un chat reactivo (MCP, Bull IA) nunca lo alcanza.
- Un push también llega afuera, pero es genérico y obliga a abrir la app. Proa suma dos cosas: **habla con los números de su cuenta** y **se resuelve en el mismo chat** (simular con costos reales y confirmar).
- Objeción probable: "al que ya está dormido y nunca vinculó el chat, ¿cómo le llegan?". Respuesta: a los nuevos se los vincula al abrir la cuenta (se previene el bache); a los ya dormidos, IOL abre la conversación con una plantilla de WhatsApp aprobada por Meta. Esto último es roadmap: no mostrarlo como hecho.

**1:05 · DEMO EN VIVO (90 s)** · celular proyectado
1. ⏩ → llega un Telegram: plata parada → `Explicame más` → `Simular` (validate con costos reales) → `Hacerlo` (link de confirmación de IOL).
2. ⏩ → caída del 9% → mensaje antipánico con historia real.
3. (Si hay) nota de voz de 20 s: "tu semana en criollo".

**2:35 · Cómo funciona (25 s)** · 1 slide con el diagrama
- Detección **determinística** + LLM solo para explicar → sin números inventados.
- Usa **N de las 34 tools** del MCP de IOL: lectura, validación y operación con confirmación.
- Guardrails: info y no asesoramiento, confirmación humana, perfil de inversor, anti-spam.

**3:00 · Por qué IOL lo quiere (20 s)**
- Activación (saldo quieto → primera inversión), retención en caídas, menos tickets de soporte y más volumen operado alineado con el cliente.
- Métrica: % de cuentas fondeadas que hacen su primera inversión.

**3:20 · Cierre (10 s)**
> "Los brokers esperan que el cliente pregunte. Nosotros hicimos uno que se adelanta. {Nombre}: tu plata, explicada antes de que preguntes."

## Slides (máx 6)

1. Título + tagline
2. Problema (1 número grande)
3. Reactivo vs proactivo (2 columnas)
4. *(demo en vivo, sin slide)*
5. Arquitectura + guardrails
6. Impacto para IOL + equipo

## Checklist de demo

- [ ] Celular con Telegram duplicado en la pantalla (scrcpy en Android / QuickTime en iPhone) o Telegram Desktop en grande
- [ ] Notificaciones de todo lo demás **apagadas**
- [ ] Datos de la demo con **montos plausibles** (no mostrar saldo real si no queremos: usar una cuenta chica o enmascarar)
- [ ] Botón ⏩ probado 5 veces
- [ ] Hotspot del celular como backup del wifi
- [ ] Video de backup abierto en otra pestaña
- [ ] Mensajes con emojis y texto corto: que se lean desde el fondo de la sala

## Lo que el jurado odia (evitar)

- Explicar el stack 2 minutos antes de mostrar algo
- "Esto en teoría haría..." → solo mostrar lo que funciona
- Leer slides
- Pasarse de tiempo
