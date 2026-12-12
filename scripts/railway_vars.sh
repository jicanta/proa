#!/usr/bin/env bash
# Carga en Railway las variables del archivo de entorno local, sin mostrarlas en pantalla.
# Uso:  bash scripts/railway_vars.sh     (después de `railway login` y `railway link`)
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
  --set "PANEL_PASSWORD=$PANEL_PASSWORD" >/dev/null
echo "Variables cargadas en Railway."
echo "Panel de operador → usuario: proa · contraseña: $PANEL_PASSWORD"
