# Recordatorio: qué no puede faltar en el pitch

> Lista para repasar antes de subir. El guion completo está en [estructura-pitch.md](estructura-pitch.md) y la demo en [guion-demo.md](guion-demo.md).

## Hay que decirlo

- [ ] **El problema en un número**: menos de 1 de cada 20 cuentas opera en un mes (BYMA, mayo 2026).
- [ ] **Por qué proactivo**: el inactivo no entra a la app, así que un chat que espera preguntas nunca lo alcanza. Proa le escribe primero.
- [ ] **La inactividad se calcula para cada usuario** (ver abajo).
- [ ] **Te conoce por lo que hacés**: el perfil sale del historial, no de un formulario. La misma caída: a Tomi le avisa, a Sofi no la molesta.
- [ ] **Un motivo real para escribir**: plata quieta, una caída, una suba, el aguinaldo. Nunca un mensaje genérico.
- [ ] **Informa, no recomienda**: las opciones son las mismas para todos; se personaliza cuándo y cómo se habla, no qué se ofrece.
- [ ] **Ningún número inventado**: el código detecta y calcula, Claude solo redacta y cada texto se valida antes de enviarse.
- [ ] **Nada se ejecuta sin confirmación** del usuario, y las operaciones de la demo son reales en el simulador.
- [ ] **Usa IOL por las dos puertas**: la API para vigilar y operar, y las tools del MCP en vivo en el chat.
- [ ] **Está deployado**: decir la URL.
- [ ] **Qué gana IOL**: reactivar, mantener y más operaciones. Próximo paso: un piloto con cuentas inactivas.

## El cálculo dinámico de la inactividad

**La idea**: no hay un plazo fijo igual para todos. Cuántos días sin operar cuentan como inactividad depende del ritmo de cada usuario.

**Cómo decirlo**:

> "Para Proa, inactivo no es 'no operó en 30 días'. Depende de cada uno: el que opera todas las semanas está inactivo a los 10 días; el que opera una vez por mes, recién a los 45. Y se va ajustando: con cada operación recalcula su ritmo, y si el usuario dice 'estoy bien así', espera más la próxima vez."

**Qué lo respalda**: medir la inactividad contra el ritmo de cada cliente rinde mejor cuando los clientes son muy distintos entre sí (Holtrop y Wieringa, 2023).

**Cuidado**: hoy es una regla definida, **no está implementada ni aparece en la demo**. Presentarlo como diseño y próximo paso ("así lo medimos"), no como algo que ya corre. Los valores (10 y 45 días) son iniciales y se calibran con datos de IOL.

## No decir

- "El 95% de las cuentas está dormida".
- "A cada uno le ofrece opciones distintas".
- "Proa nunca empuja a operar".
- Cifras de impacto propias: no hay datos de usuarios reales.
