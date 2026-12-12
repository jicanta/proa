# Puntos clave para vender Proa

> Foco: **reactivar** a los inactivos, **mantener** a los activos y que **operen más**. Guion completo en [estructura-pitch.md](estructura-pitch.md).

## La frase

"Para reactivar a alguien que no entra, no podés esperarlo adentro. Proa va a donde está, le habla de su plata y le deja resolverlo en dos toques."

## El problema

- 24,6 M de cuentas de inversión; solo ~1,09 M operan en un mes: menos de 1 de cada 20 (BYMA, mayo 2026). No decir "95% dormidas".
- El problema no es abrir la cuenta, es usarla.
- Todo asistente actual (MCP de IOL, Bull IA) es reactivo: necesita que el usuario entre y pregunte. El inactivo no entra.

## Los tres diferenciales (van juntos)

1. **Llega afuera de la app**, por WhatsApp o Telegram, que el usuario ya mira todos los días.
2. **Habla de su cuenta con sus números**: "tus $250.000 llevan 47 días quietos y perdieron $Z", no "hay oportunidades en el mercado".
3. **Se resuelve en el chat**: explicar, simular con costos reales y confirmar, sin abrir la app ni loguearse.

Un push o un mail solo cumplen el primero.

## Por qué no es spam

- Detección por reglas en código; el LLM solo redacta. Ningún número inventado.
- Cada umbral se ajusta al perfil: el mismo evento genera mensajes distintos para cada persona.
- Al usuario activo se le escribe menos; al que está en bache, más. Si ignora, Proa retrocede.
- El agente nunca opera solo: siempre confirma un humano.

## Por qué IOL lo quiere

- **Reactivar** (plata parada): saldo quieto que pasa a estar invertido.
- **Mantener** (antipánico): el usuario acompañado no se va en la primera caída.
- **Más operaciones** (anti-euforia y rotación): cada aviso termina en una operación lista para confirmar, con costos a la vista.
- Métrica: baches cerrados, plata reactivada y operaciones originadas en un aviso de Proa.

## Objeciones y respuestas

| Objeción | Respuesta |
|---|---|
| "Al que ya está dormido y nunca vinculó el chat, ¿cómo le llegan?" | A los nuevos se los vincula al abrir la cuenta. A los ya dormidos, IOL abre la conversación con una plantilla de WhatsApp aprobada por Meta (roadmap). |
| "No operar no es estar dormido" | De acuerdo: al holder invertido y tranquilo no se lo molesta. El objetivo es el que tiene plata parada o se asustó. |
| "Los push de brokers aumentan las operaciones riesgosas" | Proa sí busca más operaciones, pero cada una nace de un hecho de la cuenta del usuario (plata quieta, ganancia sin asegurar), con costos a la vista, umbral según su perfil y confirmación humana. No es un push de "comprá ahora". |

## Estado real (no vender de más)

- Funciona hoy: plata parada, antipánico, anti-euforia, perfil por historial, redactor validado, ejecución en el simulador.
- Roadmap: medición del bache por ritmo propio, mensaje "mientras no mirabas", plantillas de WhatsApp.
