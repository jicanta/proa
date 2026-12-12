# Cómo deployar Proa

Guía para quien clona el repo y lo sube a Railway con su propia cuenta. Lleva unos 10 minutos.

Proa es **un solo proceso** (definido en `Dockerfile`): panel web + bot de Telegram + loop que revisa la cuenta. No necesita base de datos.

## Antes de empezar

1. **Una cuenta de Railway que pueda deployar código.** Registrate en [railway.com](https://railway.com) con tu GitHub. Si la cuenta queda en "Limited Trial" o con el trial vencido, Railway no deja deployar: hay que activar el plan Hobby (USD 5).
2. **La CLI de Railway**:
   ```bash
   npm i -g @railway/cli        # o: curl -fsSL https://railway.com/install.sh | sh
   ```
3. **El archivo `.env`.** No está en el repo. Pedíselo a Nacho **por privado** (no por el Discord del evento) y guardalo en la raíz del repo. Tiene las credenciales de la cuenta de IOL del simulador, la API key de Anthropic y el token del bot de Telegram. Git lo ignora: no lo subas.

## Pasos

```bash
git clone https://github.com/jicanta/proa.git && cd proa     # o `git pull` si ya lo tenés
# copiá acá el .env que te pasaron

railway login                        # abre el navegador
railway init --name proa             # crea el proyecto (si pregunta, elegí tu workspace)
railway add --service proa           # crea el servicio vacío
railway service link proa            # lo deja seleccionado (si dice que ya está, seguí)

bash scripts/railway_vars.sh         # carga las variables. ANOTÁ la contraseña del panel que muestra
uv run python scripts/railway_volume.py   # disco /data para el estado y el token del MCP (necesita RAILWAY_TOKEN, ver abajo)
railway up --ci                      # construye la imagen y deploya (2 a 4 minutos)
railway domain --port 8000           # genera la URL pública y la muestra
```

### Opcional pero recomendado: activar el MCP de IOL

Sin este paso Proa funciona igual, pero el chat no consulta las tools de IOL en vivo y "Proteger" no crea un stop loss real (usa un piso que vigila Proa). Hacelo **antes** de `bash scripts/railway_vars.sh`, o volvé a correr ese script después:

```bash
uv sync                                  # necesita uv: https://docs.astral.sh/uv/
uv run python scripts/mcp_login.py       # abre el navegador: entrá con el usuario y la contraseña de IOL del .env
bash scripts/railway_vars.sh
railway service redeploy                 # solo si ya habías deployado
```

En la pantalla de IOL elegí el modo **Automático**. Es la cuenta del simulador y Proa pide confirmación antes de cada operación.

**La autorización del MCP no puede estar en dos lugares.** IOL cambia el refresh token cada vez que se renueva (cada 15 minutos), así que si dos procesos usan la misma autorización, el primero que renueva deja inválido al otro. Por eso:

- Hacé tu propio login en lugar de copiar el archivo `.mcp-auth/` de otra máquina, o
- pasale la tuya al deploy con `bash scripts/railway_persistence.sh --con-mcp`, que la sube y la retira de tu máquina.

El deploy necesita el volumen `/data` para guardar los tokens renovados. Sin volumen, el MCP deja de funcionar en el siguiente reinicio.

## Verificar que quedó andando

1. Abrí `https://TU-DOMINIO/health`. Tiene que responder `"status":"ok"` y un autochequeo: `iol_api: true`, `iol_mcp_tools: 42` (0 si el MCP no está autorizado), `estado_persistente: true` (false si falta el volumen) y la versión deployada.
2. Abrí `https://TU-DOMINIO/`. Pide usuario `proa` y la contraseña que mostró `railway_vars.sh`. Es el panel de operador.
3. En Telegram, mandale `/start` a **@Varela32bot** y respondé las 4 preguntas. El estado no viaja entre máquinas: hay que dar `/start` de nuevo en el deploy.
4. En el panel, tocá **"⏩ Pasan 5 días con la plata quieta"**. Tiene que llegar el aviso al chat.
5. Avisá la URL al equipo y pegala en el `README.md`.

## ⚠️ Un solo proceso por bot

Telegram entrega los mensajes a **un solo proceso** por bot. Si Proa está deployado y además alguien lo corre en su máquina con el mismo token, se roban los mensajes entre sí y el bot responde a medias.

**Apenas el deploy esté arriba, quien lo tenga corriendo en local lo tiene que apagar**: `Ctrl+C` en la terminal, o `pkill -f "uvicorn app.web:app"`.

Para seguir desarrollando en local después del deploy, creá otro bot con @BotFather y poné ese token en tu `.env`.

## Actualizar el deploy

Desde la máquina de quien creó el proyecto:

```bash
git pull
railway up --ci
```

### Desde otra máquina, sin su cuenta

1. El dueño del proyecto crea un **token de proyecto**: en Railway, proyecto `proa` → **Settings → Tokens → New Token**, entorno `production`. Lo pasa por privado.
2. Quien va a deployar agrega una línea a su `.env`: `RAILWAY_TOKEN=el-token`.
3. Corre:
   ```bash
   git pull
   bash scripts/redeploy.sh
   ```
   El script corre los tests, sube el código y verifica que `/health` responda.

El token solo sirve para ese proyecto y se puede borrar desde el mismo lugar cuando termine la hackathon.

## Si algo falla

| Síntoma | Qué mirar |
|---|---|
| El build falla | `railway logs --build`. La imagen se prueba en local con `docker build -t proa . && docker run -p 8000:8000 --env-file .env proa` |
| `/health` no responde | `railway logs`. Si no hay dominio: `railway domain --port 8000` |
| El bot no contesta | En `railway logs` aparece `Conflict`: hay otro proceso usando el mismo bot (ver la sección anterior) |
| `auth falló: HTTP 401` en los logs | Usuario o contraseña de IOL mal cargados: revisar el `.env` y volver a correr `bash scripts/railway_vars.sh` |
| El panel pide contraseña y no la tenés | `railway variables --kv` muestra `PANEL_PASSWORD` |
| Confirmar una operación dice "no se ejecutó" | Falta la variable `PROA_TRADING=simulador`: volver a correr `bash scripts/railway_vars.sh` |
| El chat no dice "🔎 Consulté en IOL (MCP)" | El MCP no está autorizado o venció: repetir la sección opcional |

## Sin la CLI: desde el panel de Railway

New Project → Deploy from GitHub repo → `jicanta/proa` (necesitás acceso al repo) → en **Variables**, pegá el contenido del `.env` con el editor "Raw" y agregá `PROA_TRADING=simulador`, `PORT=8000`, `STATE_PATH=/data/state.json`, `MCP_AUTH_PATH=/data/mcp.json` y un `PANEL_PASSWORD` → en **Settings**, agregá un volumen montado en `/data` y generá un dominio para el puerto 8000.

## Plan B si Railway no se puede usar

- **Render** (gratis): New → Web Service → conectar el repo → Runtime "Docker" → cargar las mismas variables. En el plan gratis el servicio se duerme tras 15 minutos sin visitas al panel, y mientras duerme el bot no responde.
- **Túnel desde una laptop**: con Proa corriendo en local, `ngrok http 8000` le da una URL pública al panel. Sirve para la demo, pero no es un deploy.
