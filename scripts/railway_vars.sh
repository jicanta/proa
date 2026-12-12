#!/usr/bin/env bash
# Carga en Railway las variables del archivo de entorno local, sin mostrarlas en pantalla.
# Uso:  bash scripts/railway_vars.sh     (después de crear el proyecto y el servicio; ver DEPLOY.md)
set -euo pipefail
cd "$(dirname "$0")/.."
ENV_FILE="${1:-.env}"
[ -f "$ENV_FILE" ] || { echo "No existe $ENV_FILE"; exit 1; }
set -a; source "$ENV_FILE"; set +a

PANEL_PASSWORD="${PANEL_PASSWORD:-$(python3 -c 'import secrets; print(secrets.token_urlsafe(9))')}"
railway variables --skip-deploys \
  --set "ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY" \
  --set "IOL_USERNAME=$IOL_USERNAME" \
  --set "IOL_PASSWORD=$IOL_PASSWORD" \
  --set "TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN" \
  --set "PROA_TRADING=simulador" \
  --set "PANEL_PASSWORD=$PANEL_PASSWORD" \
  --set "PORT=8000" \
  --set "STATE_PATH=/data/state.json" \
  --set "MCP_AUTH_PATH=/data/mcp.json" >/dev/null

# Autorización del MCP de IOL (si ya se hizo `scripts/mcp_login.py`): el deploy arranca con ese token.
if [ -f .mcp-auth/iol.json ]; then
  railway variables --skip-deploys --set-from-stdin IOL_MCP_AUTH_JSON < .mcp-auth/iol.json >/dev/null
  echo "Autorización del MCP de IOL cargada."
fi
echo "Variables cargadas en Railway."
echo "Panel de operador → usuario: proa · contraseña: $PANEL_PASSWORD"
