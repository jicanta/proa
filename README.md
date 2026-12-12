# HackaIOL: hoy, sábado 12/12, de 11 a 19 h

> Hackathon de IA de **Computer Society ITBA + IOL Inversiones**. Equipos de 3. Hay que construir algo con IA sobre el **MCP de IOL**.
> Bases completas: [hackathon/bases.md](docs/hackathon/bases.md)

## ⏰ ANTES DE SALIR (checklist de 10 minutos)

- [ ] **Cuenta IOL**: al menos 1 integrante con cuenta IOL activa, usuario y contraseña a mano, y 2FA en el celular.
- [ ] **Probar el MCP ya mismo**: en claude.ai → Settings → Connectors → *Add custom connector* → `https://mcp.invertironline.com`, login con IOL, modo **Solo lectura**. Preguntar: "¿Cómo está mi cartera?". Si funciona, la integración está validada.
- [ ] **Token del MCP para el backend** (si da el tiempo): `npx @modelcontextprotocol/inspector` → URL `https://mcp.invertironline.com` → "Quick OAuth Flow". Ver [tech/iol-mcp-y-api.md](docs/tech/iol-mcp-y-api.md).
- [ ] **API key de Anthropic** (o la del LLM que usemos) con crédito cargado.
- [ ] **Bot de Telegram**: hablarle a @BotFather → `/newbot` → guardar el token. (2 minutos, y es nuestro canal "proactivo").
- [ ] Repo en GitHub creado y los 3 con acceso.
- [ ] Laptops cargadas, cargadores, zapatilla eléctrica, celular con Telegram.
- [ ] **Llegar puntual**: no aceptan a nadie que llegue tarde (lo dicen las bases).

## 🧭 Qué hay en este folder

| Carpeta | Qué tiene |
|---|---|
| [hackathon/bases.md](docs/hackathon/bases.md) | Lo que sabemos del evento (sacado del sitio) + preguntas para los organizadores |
| [hackathon/plan-del-dia.md](docs/hackathon/plan-del-dia.md) | Plan hora por hora, roles, code freeze |
| [hackathon/consejos-para-ganar.md](docs/hackathon/consejos-para-ganar.md) | Consejos de hackathon investigados (con fuentes) |
| [ideas/idea-principal.md](docs/ideas/idea-principal.md) | **El agente proactivo**: concepto, watchers, guardrails, demo |
| [ideas/otras-ideas.md](docs/ideas/otras-ideas.md) | Alternativas y add-ons, con un scoring |
| [tech/iol-mcp-y-api.md](docs/tech/iol-mcp-y-api.md) | MCP de IOL: 34 tools, OAuth, REST, WebSocket, snippets |
| [tech/arquitectura.md](docs/tech/arquitectura.md) | Arquitectura del MVP y stack |
| [research/papers-y-evidencia.md](docs/research/papers-y-evidencia.md) | Papers: educación financiera, sesgos, nudges, robo-advisors, LLMs |
| [research/mercado-argentina.md](docs/research/mercado-argentina.md) | Datos de Argentina: inversores, competencia, regulación CNV |
| [pitch/estructura-pitch.md](docs/pitch/estructura-pitch.md) | Guion del pitch + demo + plan B |

## 🎯 La idea en una línea

**Un agente que te habla primero.** Mira tu cuenta de IOL todo el tiempo y te avisa por Telegram cuando pasa algo que importa: "tenés $200.000 parados que pierden contra la inflación", "mañana cobrás un dividendo", "esta acción cayó 8%, no entres en pánico, esto es lo que pasa". Lo explica en criollo y a tu nivel, te enseña un concepto por vez sobre **tu propia plata** y te deja actuar con un toque, siempre validando primero y con tu confirmación.

Los apps de hoy son **reactivos**: el principiante no sabe qué preguntar, así que no pregunta nada. Nuestro agente es **proactivo**.
