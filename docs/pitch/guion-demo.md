# Guion de la demo

> Tres demos, una por objetivo. Números verificados contra el simulador el 12/12/2026 a las 15:30 con las plantillas (sin Claude ni Telegram). Los montos cambian si se opera en la cuenta: repasar antes de salir.

## Orden y tiempos (90 s)

| # | Demo | Objetivo | Tiempo |
|---|---|---|---|
| 1 | Aguinaldo y plata parada, hasta la caución ejecutada | Reactivar | 45 s |
| 2 | La misma caída para Sofi y para Tomi | Mantener (y personalización) | 35 s |
| 3 | Suba fuerte y rotación | Más operaciones | Solo si sobra tiempo o en preguntas |

## Demo 1: reactivar (cuenta real)

**Decir antes**: "Esta persona fondeó la cuenta y no volvió. Se viene el aguinaldo. Miren lo que le llega."

| Paso | Qué tocar | Qué aparece |
|---|---|---|
| 1 | Panel: "Cuenta real del simulador" | "Ya te conozco" |
| 2 | Panel: botón de aguinaldo (en desarrollo) | Aviso de aguinaldo con la plata quieta de la cuenta. **Completar el texto exacto cuando esté listo** |
| 2 (plan B) | Panel: "Pasan 5 días con la plata quieta" | "Tenés $7.641.621 sin invertir hace 4 días hábiles... pierde unos $168.116 por mes" |
| 3 | Celular: `Simular` | Interés de 1 día y costos reales de la caución al 20% anual |
| 4 | Celular: `Hacerlo`, después `25%` | Resumen para revisar |
| 5 | Celular: `Confirmar` | Caución ejecutada en el simulador |
| 6 | Panel: tarjeta "Impacto" | Plata puesta a rendir y operaciones confirmadas |

**Decir al cerrar**: "No abrió la app, no buscó nada. Dos toques y esa plata dejó de estar quieta."

- El mensaje dice que la caución **no le gana a la inflación** (recupera el 76% de lo que pierde). Es verdad y conviene decirlo: "Proa no vende, muestra el número real".
- `Explicame más` tarda más: usarlo solo si sobra tiempo.

## Demo 2: mantener (personas)

**Decir antes**: "Misma acción, misma caída real, dos personas distintas."

Caída a elegir en el desplegable: **23/07/2026 · bajó 9,2%**.

| Paso | Qué tocar | Qué aparece |
|---|---|---|
| 1 | Panel: "Sofi" | "No vendiste en ninguna caída. Para mí sos: Holder de acero" |
| 2 | Panel: caída del 23/07/2026 | Nada en el celular. El panel dice que para este perfil Proa decide no mandar aviso |
| 3 | Panel: "Tomi" | "Vendiste en todas. Para mí sos: Trader inquieto" |
| 4 | Panel: caída del 23/07/2026 | Aviso de GOOGL −9,2% con `Mantener`, `Proteger`, `Vender una parte` |

**Decir al cerrar**: "A la que aguanta no la molestamos. Al que vende en pánico le escribimos antes de que venda."

**Alternativa** (si prefieren que a las dos les llegue algo): caída del **21/04/2025 · bajó 22,0%**. A Sofi le ofrece `Mantener`, `Comprar más`, `Proteger`; a Tomi `Mantener`, `Proteger`, `Vender una parte`, con otro tono.

**No usar** la caída del 02/11/2026: para Sofi queda al límite del umbral (14,5% contra 14,3%) y puede no disparar.

## Demo 3: más operaciones (Sofi)

| Paso | Qué tocar | Qué aparece |
|---|---|---|
| 1 | Panel: "Sofi", después "Suba fuerte" | "GOOGL subió 109,7% desde que la compraste: vas ganando $457.546" con destinos (SPY, QQQ, GD30) |
| 2 | Celular: `Rotar una parte`, elegir destino y porcentaje | Resumen con comisiones |
| 3 | Celular: `Confirmar` | Venta y compra en el simulador |

Con Tomi no hay aviso de suba (recompró hace poco): sirve como segundo ejemplo de que Proa no escribe por escribir.

## Aguinaldo (en desarrollo)

- **Dónde va**: es el paso 2 de la demo 1. De ahí sigue el mismo recorrido: `Simular`, `Hacerlo`, `Confirmar`. Para eso el aviso tiene que traer los mismos botones y el monto que usa plata parada.
- **Regla de corte**: si a las **16:30** no funciona de punta a punta en el celular real, se usa el paso 2 (plan B), que ya está verificado, y se cambia la frase de entrada por "No va a abrir la app".
- **Cuidados del mensaje**: Proa no sabe si el usuario cobra aguinaldo ni cuánto. Decirlo en condicional o basarlo en sus depósitos; no estimar un monto que no salga de la cuenta.

## Antes de salir

- [ ] `PROA_TRADING=simulador` puesto (si no, confirmar falla).
- [ ] Alguien le dio `/start` al bot desde el celular que se proyecta.
- [ ] "Reiniciar la demo" en el panel, justo antes de empezar.
- [ ] Saldo en pesos mayor a $400.000 (el 25% tiene que superar el mínimo de caución de $100.000).
- [ ] Ensayar el recorrido completo dos veces en el celular real, cronometrado.
- [ ] Video de respaldo grabado con este mismo guion.

## Si algo falla

| Falla | Qué hacer |
|---|---|
| El aviso tarda (Claude) | Seguir hablando 3 segundos; si la API falla, sale la plantilla sola |
| IOL no responde | Pasar al video de respaldo |
| Confirmar falla | Mostrar el resumen previo: "acá el usuario confirma y se ejecuta" |
