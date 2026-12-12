# IOL: MCP, REST y WebSocket para un agente proactivo

> Relevado el 12/12/2026 ~09:50 ART. **[VERIFICADO]** = lo vi en una página o respuesta HTTP real (cito la fuente).
> **[INFERENCIA]** = conclusión mía, no confirmada: probarla temprano.

## TL;DR arquitectura recomendada

**Híbrido: un loop de datos determinístico por REST/WebSocket + Claude con el MCP de IOL para razonar y explicar + Telegram para el push.**

```
[scheduler / asyncio loop]  cada 1-5 min + WebSocket en vivo
   │  REST api.iolinversiones.com (password grant + refresh, sin navegador)
   │  WS wss://stream-marketdata.invertironline.com (trades/quotes)
   ▼
[reglas baratas en Python]  ¿cambió algo relevante? (precio ±X%, caución > Y%, evento corporativo, saldo ocioso)
   │ solo si hay "trigger"
   ▼
[Claude Messages API + mcp_servers → mcp.invertironline.com]  (token OAuth del usuario, modo Solo lectura / Confirmar operaciones)
   │ arma el mensaje: qué pasó, por qué importa, qué haría (validate_order, sin ejecutar)
   ▼
[Telegram Bot API sendMessage]  → el usuario recibe el aviso y, si hay operación, el link de confirmación de IOL
```

Por qué así:
- El **loop de fondo no depende del OAuth del MCP**. La REST se autentica con usuario/contraseña y `refresh_token` de 30 días, así que corre sola sin navegador. **[VERIFICADO /docs/auth]**
- El **LLM se llama solo cuando hay un trigger**. Sale más barato y rápido, y es más fácil de demostrar.
- El **MCP aporta las tools "de alto nivel"** (curvas, analytics de renta fija, `validate_order`, DDJJ) y los **modos de acceso** (Solo lectura / Confirmar operaciones), que son el argumento de seguridad en el pitch.
- **Plan B (si a las 13h el OAuth del MCP no salió):** usar Claude con *tool use* propio. Se definen 4-5 tools que envuelven la REST (`get_positions`, `get_quote`, `get_bars`, `estimate_order`) y **no se expone ninguna que opere**. Así la demo sale igual.
- **Push:** Telegram (bot con @BotFather en 2 minutos, sin aprobación). WhatsApp exige Meta Business o el sandbox de Twilio: no vale la pena en un día. **[INFERENCIA]**

## MCP: herramientas y modos

**[VERIFICADO https://mcp.invertironline.com/documentacion-tecnica]**
- Endpoint `https://mcp.invertironline.com` · transporte Streamable HTTP · OAuth 2.0 con consentimiento del usuario · alcance: "Solo la cuenta autenticada del usuario en IOL". El usuario puede revocarlo desde su cuenta.
- **34 tools.**
  - Lectura (22): `get_portfolio, get_balance, get_activities, get_asset_quote, get_asset_info, get_price_history, get_options_chain, get_next_corporate_events, get_caucion_rates, get_caucion_rate, get_fixed_income_analytics, simulate_fixed_income_by_amount, simulate_fixed_income_by_nominals, get_yield_curves, get_yield_curve, get_yield_curve_history, get_yield_curve_instruments, simulate_yield_curve, get_fci_funds, get_order_status, get_stop_loss_and_take_profit, get_ddjj`.
  - Validación, que no envía nada (4): `validate_order, validate_caucion, validate_fci_subscription, validate_fci_redemption`.
  - Operativas (8): `accept_ddjj, place_order, cancel_order, place_caucion, subscribe_fci, redeem_fci, create_stop_loss_or_take_profit, delete_stop_loss_or_take_profit`.
- **Modos de acceso:**
  - *Automático*: ejecuta las operaciones después de validarlas.
  - *Confirmar operaciones*: órdenes, cauciones y FCI "solo desde un link de confirmación". Las tools de ejecución directa quedan **ocultas y deshabilitadas**.
  - *Solo lectura*: solo se exponen las tools de consulta.
- El modo se elige al vincular la cuenta. Para cambiarlo, el usuario se lo pide a la IA, que devuelve un link de configuración de un solo uso. El modo se guarda en el servidor y cada cambio queda registrado.
- El MCP "no registra ni almacena el contenido de las conversaciones". La página también aclara que "no constituye asesoramiento financiero".
- **No documentado ahí:** tiempo de vida del token del MCP, scopes, redirect URIs permitidas y rate limits.

**Para la demo:** vincular en **Confirmar operaciones**. El agente propone, hace `validate_order` y manda por Telegram el link de confirmación de IOL, y el humano aprueba. Es "proactivo pero con humano en el loop". Si no van a mostrar operaciones, usen **Solo lectura**. **[INFERENCIA]** Además conviene sumar defensa en profundidad del lado de Anthropic: allowlist de tools en `mcp_toolset`.

## OAuth / conexión programática (hallazgos)

**[VERIFICADO: respuestas HTTP reales, textuales]**

`GET https://mcp.invertironline.com/.well-known/oauth-protected-resource` → 200
```json
{"resource":"https://mcp.invertironline.com","authorization_servers":["https://mcp.invertironline.com"]}
```
`GET https://mcp.invertironline.com/.well-known/oauth-authorization-server` → 200
```json
{"issuer":"https://mcp.invertironline.com","authorization_endpoint":"https://mcp.invertironline.com/authorize","token_endpoint":"https://mcp.invertironline.com/token","response_types_supported":["code"],"grant_types_supported":["authorization_code","refresh_token"],"code_challenge_methods_supported":["S256"],"token_endpoint_auth_methods_supported":["none"],"registration_endpoint":"https://mcp.invertironline.com/register"}
```
- Un `POST /` o `POST /mcp` sin token devuelve `401` con `www-authenticate: Bearer resource_metadata="https://mcp.invertironline.com/.well-known/oauth-protected-resource"`. Es el flujo estándar de autorización MCP.
- `/.well-known/openid-configuration` devuelve 401: no hay OIDC.

**Qué significa:**
- **Sí, un backend propio puede ser cliente MCP.** Hay **Dynamic Client Registration** (`/register`), cliente público (`token_endpoint_auth_methods: none`) y PKCE S256. Lo deduzco de la metadata publicada; no registré un cliente para no ensuciar su servidor.
- Se anuncia `refresh_token`, así que después de **un** consentimiento en el navegador el backend puede renovar el token solo. **[INFERENCIA]** No se sabe cuánto dura cada token. Logueen `expires_in`.
- **[INFERENCIA, a probar ya]** No sabemos qué `redirect_uris` acepta `/register`. Lo más rápido es correr `npx @modelcontextprotocol/inspector` → Streamable HTTP → URL `https://mcp.invertironline.com` → "Quick OAuth Flow" (este paso a paso está **[VERIFICADO]** en los docs de Anthropic) y copiar el `access_token` (y el `refresh_token`, si lo muestra). Si el inspector anda, `http://localhost` se acepta como redirect.
- No hay "scopes" en la metadata; el alcance lo define el consentimiento más el modo de acceso.
- **Anthropic MCP connector [VERIFICADO platform.claude.com/docs/en/agents-and-tools/mcp-connector]:**
  - beta header `mcp-client-2025-11-20`.
  - `mcp_servers=[{"type":"url","url":..., "name":..., "authorization_token":...}]` más `tools=[{"type":"mcp_toolset","mcp_server_name":...}]`.
  - Soporta Streamable HTTP y SSE. **Solo tool calls**: no hay resources ni prompts.
  - Textual: "API consumers are expected to handle the OAuth flow and obtain the access token prior to making the API call, and to refresh the token as needed."
  - Allowlist: `default_config: {"enabled": false}` más `configs: {"get_portfolio": {"enabled": true}, ...}`.
  - No es elegible para ZDR.
- Alternativa sin pasar el token a Anthropic: SDK `mcp` de Python (`streamablehttp_client` + `ClientSession`) con helpers `pip install "anthropic[mcp]"`. Es más código. Para la hackathon conviene el connector.

## REST + WebSocket

**[VERIFICADO /api/llms (OpenAPI 3.1.2 → markdown), Postman, /docs/auth]**
- Base `https://api.iolinversiones.com` (`GET /health` → 200 `{"status":"ok"}`, probado hoy).
- Formato de respuesta: `{meta:{trace_id,...}, data:..., error:null}`.
- **Auth:** `POST /auth/token` JSON:
  - `{"grant_type":"password","username","password"}` (mismas credenciales que la app).
  - `{"grant_type":"refresh_token","refresh_token"}` para renovar.
  - Respuesta en `data.access_token`, `data.refresh_token`, `expires_in: 900`, `expires_at`. El access token dura **15 min**; el refresh, **30 días**.
- **Endpoints útiles para el agente** (todos con `Authorization: Bearer`):
  - `GET /broker/accounts/{AR|US}/balances` · `GET /broker/accounts/AR/positions?valuation_currency=ARS`
  - `GET /broker/accounts/activities?start_date&end_date&country=all&currency=all&state=all` · `.../activities/operations?...`
  - `GET /broker/accounts/AR/portfolio/history?start_date&end_date`
  - `GET /broker/assets/GGAL?market=BCBA` · `/broker/assets/types?country=AR` · `/broker/assets/panels?country=AR&asset_type=acciones`
  - `GET /broker/market-data/GGAL/quote?market=BCBA&term=T1` (precio en `data.prices.current`, variación en `data.change.percent`) · `/depth` · `/options` · `/bars?market=BCBA&from=YYYY-MM-DD 00:00:00&to=...`
  - `GET /broker/market-data/screener?country=AR&asset_type=acciones&panel=merval&term=T1`
  - `GET /broker/market-data/repos/terms?currency=ARS` · `/repos/quotes?term_id=1&currency=ARS` (cauciones)
  - `POST /broker/orders/estimate` (costos sin operar) · `POST /broker/orders` (exige header `X-Idempotency-Key` UUID; body `symbol, market_id, side, order_type, due_date, limit_price|notional...`) · `DELETE /broker/orders/:id`
  - Cauciones `POST /broker/repos[/estimate]`, FCI `/broker/mutual-funds/subscriptions|redemptions[/validate]`, Watchlists CRUD `/broker/watchlists`.
- **No hay archivo OpenAPI JSON público enlazado.** Sí está el markdown generado desde OpenAPI 3.1.2 en `/api/llms` (~108 KB, ideal para pasárselo a un LLM).
- **Sandbox: no encontré ninguno.** Ni docs ni llms.txt lo mencionan, y el tutorial de órdenes dice "con dinero real". **Rate limits REST: no documentados.**

**WebSocket [VERIFICADO /IOL-WebSocket-Guia-para-IA.md]** (solo market data, no sirve para operar ni para consultar la cuenta)
- `wss://stream-marketdata.invertironline.com` (ojo: dominio **invertironline**, no iolinversiones).
- El primer mensaje es `{"action":"auth_token","token":"<access_token>"}`. Respuesta: `{"type":"Success","code":200,"msg":"Connected"}`.
- Suscripción, **siempre con las 3 claves**: `{"action":"subscribe","trades":["GGAL|BCBA|T0"],"quotes":["GGAL|BCBA|T0"],"order_book":[]}`.
- Límites: máx. 50 títulos por conexión en quotes/trades y 1 título de `order_book` por conexión.
- Heartbeat: el **cliente** manda `{"action":"ping"}` cada 15 s. Si no lo hace, el servidor cierra la conexión.
- Mensajes:
  - `T` (trades): `msg.P` último precio, `msg.V` variación % del día, `TS`/`TP` volumen acumulado.
  - `Q` (puntas): `msg.V[]` BID/OFFER con `P` y `X`.
  - `B` (libro, 5 niveles).
- Errores `{"type":"Error","code":401,"msg":"Authentication Error"}`; también 400 si falta una clave y 429 si hay demasiados mensajes.
- Un token vencido (15 min) obliga a renovar y **reconectar**. Fuera de horario no llegan datos, y eso no es un error.

**API legacy** `https://api.invertironline.com/Help` (responde 200). Es la API vieja (`/token` form-urlencoded + `/api/v2/...`). **[INFERENCIA]** No la usen: la nueva está mejor documentada.

## Snippets

```python
# pip install httpx anthropic python-telegram-bot==21.*  (o solo httpx para Telegram)
import os, time, uuid, httpx
API = "https://api.iolinversiones.com"

class IOLRest:
    """Token REST con auto-refresh (access 15 min, refresh 30 días)."""
    def __init__(self): self.tok = None; self.exp = 0
    def _auth(self, body):
        r = httpx.post(f"{API}/auth/token", json=body, timeout=20); r.raise_for_status()
        d = r.json()["data"]; self.tok = d; self.exp = time.time() + d["expires_in"] - 60
    def token(self):
        if self.tok is None:
            self._auth({"grant_type": "password", "username": os.environ["IOL_USERNAME"],
                        "password": os.environ["IOL_PASSWORD"]})
        elif time.time() > self.exp:
            try: self._auth({"grant_type": "refresh_token", "refresh_token": self.tok["refresh_token"]})
            except httpx.HTTPStatusError: self.tok = None; return self.token()
        return self.tok["access_token"]
    def get(self, path, **params):
        r = httpx.get(f"{API}{path}", params=params, timeout=20,
                      headers={"Authorization": f"Bearer {self.token()}"})
        r.raise_for_status(); return r.json()["data"]

iol = IOLRest()
q = iol.get("/broker/market-data/GGAL/quote", market="BCBA", term="T1")
print(q["prices"]["current"], q["change"]["percent"])
```

```python
# Claude + MCP de IOL vía MCP connector. MCP_TOKEN = access_token OAuth del MCP (inspector o flujo PKCE propio)
import anthropic
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY en el entorno
READ = ["get_portfolio", "get_balance", "get_asset_quote", "get_price_history",
        "get_next_corporate_events", "get_caucion_rates", "get_fixed_income_analytics", "validate_order"]
resp = client.beta.messages.create(
    model="claude-opus-5-5", max_tokens=1500,
    system="Sos un asistente de inversiones proactivo. Nunca ejecutes operaciones; solo validá y explicá. Respondé en 5 líneas para Telegram.",
    messages=[{"role": "user", "content": f"Trigger: GGAL cayó {q['change']['percent']}% hoy. Revisá mi cartera y decime si me afecta y qué opciones tengo."}],
    mcp_servers=[{"type": "url", "url": "https://mcp.invertironline.com", "name": "iol",
                  "authorization_token": os.environ["IOL_MCP_TOKEN"]}],
    tools=[{"type": "mcp_toolset", "mcp_server_name": "iol",
            "default_config": {"enabled": False},
            "configs": {t: {"enabled": True} for t in READ}}],
    betas=["mcp-client-2025-11-20"],
)
texto = "".join(b.text for b in resp.content if b.type == "text")
```

```python
# Refresh del token MCP (cliente público, sin secret). client_id = el que devolvió /register (o el del inspector)
def refresh_mcp(refresh_token, client_id):
    r = httpx.post("https://mcp.invertironline.com/token", data={
        "grant_type": "refresh_token", "refresh_token": refresh_token, "client_id": client_id,
        "resource": "https://mcp.invertironline.com"})  # resource: RFC 8707, lo pide la spec MCP [INFERENCIA]
    r.raise_for_status(); return r.json()   # {access_token, refresh_token?, expires_in}
```

```python
# Telegram push: crear bot con @BotFather, mandarle /start, sacar chat_id de getUpdates
def tg_send(text):
    t = os.environ["TG_TOKEN"]
    httpx.post(f"https://api.telegram.org/bot{t}/sendMessage",
               json={"chat_id": os.environ["TG_CHAT_ID"], "text": text, "disable_web_page_preview": True})
# chat_id: GET https://api.telegram.org/bot<TOKEN>/getUpdates → result[0].message.chat.id

# Loop proactivo mínimo (o APScheduler / cron en Railway/Fly)
last = {}
while True:
    for s in ["GGAL", "YPFD", "AL30"]:
        p = iol.get(f"/broker/market-data/{s}/quote", market="BCBA", term="T1")["change"]["percent"]
        if abs(p) >= 3 and last.get(s) != round(p):   # dedupe
            last[s] = round(p); tg_send(explicar_con_claude(s, p))  # función con el snippet de arriba
    time.sleep(120)
```

```python
# WebSocket (opcional, para "tiempo real" en la demo). pip install websockets
import asyncio, json, websockets
async def stream(symbols, on_trade):
    async with websockets.connect("wss://stream-marketdata.invertironline.com") as ws:
        await ws.send(json.dumps({"action": "auth_token", "token": iol.token()})); print(await ws.recv())
        await ws.send(json.dumps({"action": "subscribe", "trades": symbols, "quotes": [], "order_book": []}))
        async def ping():
            while True: await asyncio.sleep(15); await ws.send('{"action":"ping"}')
        asyncio.create_task(ping())
        async for raw in ws:
            m = json.loads(raw)
            if m.get("type") == "T": on_trade(m["msg"]["S"], m["msg"]["P"], m["msg"]["V"])
# reconectar cada ~14 min con token nuevo (vence a los 15)
```

## Riesgos y gotchas

- **Dinero real, sin sandbox.** No llamen `POST /broker/orders` ni tools operativas en la demo. Usen `estimate`/`validate_*` y el modo **Confirmar operaciones** o **Solo lectura** del MCP, y además pongan allowlist en `mcp_toolset`. Si tocan órdenes, usen `X-Idempotency-Key` siempre.
- **Tokens de 15 min (REST/WS).** Renuevan con el refresh token. En WS hay que reconectar. El token del MCP es aparte (otro emisor, `mcp.invertironline.com`), con vida desconocida: guarden el `refresh_token` y logueen `expires_in`.
- **2FA:** las docs de la REST no dicen cómo interactúa con el password grant. La página del MCP "recomienda" 2FA. **Prueben el login REST con la cuenta real antes de las 12h.** **[INFERENCIA]** Si la cuenta tiene 2FA, el password grant podría fallar.
- **Redirect URIs del DCR desconocidas.** Si `localhost` no funciona, usen el inspector, o un túnel (ngrok/cloudflared) con callback HTTPS.
- **Rate limits REST no documentados.** El WS responde 429 si se mandan demasiados mensajes. Hagan polling cada 1-5 min y cacheen.
- **El MCP connector solo hace tool calls**, sin resources ni prompts. El servidor MCP tiene que ser público, y lo es. Cada request a Claude con MCP vuelve a listar las tools, lo que suma latencia, así que el LLM va **solo** en los triggers.
- **Horario de mercado:** BYMA opera ~11-17h ART. Fuera de ese horario el WS no manda trades. Para la demo después de las 17h, tengan un "modo replay" con `/bars` o datos grabados.
- **Privacidad:** el token del MCP viaja a Anthropic (el connector no es ZDR). Avísenlo en el pitch, o usen el SDK MCP local.
- **Disclaimer:** "no constituye asesoramiento financiero" (el texto está en la página del MCP). Pónganlo en cada push.

## URLs

- MCP: https://mcp.invertironline.com · docs https://mcp.invertironline.com/documentacion-tecnica
- Metadata OAuth: https://mcp.invertironline.com/.well-known/oauth-protected-resource · https://mcp.invertironline.com/.well-known/oauth-authorization-server · `/authorize` `/token` `/register`
- Dev portal: https://developers.iolinversiones.com/llms.txt · /docs/quickstart (first-quote, first-order, realtime) · /docs/auth · /docs/websocket · /docs/resources
- REST en markdown para IA: https://developers.iolinversiones.com/api/llms
- Postman: https://developers.iolinversiones.com/iol-api.postman_collection.json
- Guía WS para IA: https://developers.iolinversiones.com/IOL-WebSocket-Guia-para-IA.md
- REST base: https://api.iolinversiones.com (`/health`) · WS: wss://stream-marketdata.invertironline.com · Legacy: https://api.invertironline.com/Help
- Anthropic MCP connector: https://platform.claude.com/docs/en/agents-and-tools/mcp-connector · Inspector: `npx @modelcontextprotocol/inspector`
- Telegram Bot API: https://core.telegram.org/bots/api#sendmessage
