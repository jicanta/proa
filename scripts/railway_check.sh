#!/usr/bin/env bash
# Revisa el deploy de Railway sin mostrar secretos: nombres de variables, volumen y últimos logs.
# Uso:  bash scripts/railway_check.sh
set -uo pipefail
cd "$(dirname "$0")/.."
if [ -z "${RAILWAY_TOKEN:-}" ] && [ -f .env ]; then set -a; source .env; set +a; fi
if [ -z "${RAILWAY_TOKEN:-}" ]; then echo "Falta RAILWAY_TOKEN"; exit 1; fi
export RAILWAY_TOKEN
SERVICE="${RAILWAY_SERVICE:-proa}"

echo "--- variables cargadas (solo nombres):"
railway variables --service "$SERVICE" --json 2>/dev/null | python3 -c "
import json, sys
names = sorted(k for k in json.load(sys.stdin) if not k.startswith('RAILWAY_'))
print(', '.join(names))
needed = ['ANTHROPIC_API_KEY', 'IOL_USERNAME', 'IOL_PASSWORD', 'TELEGRAM_BOT_TOKEN', 'PROA_TRADING', 'PANEL_PASSWORD', 'STATE_PATH']
missing = [n for n in needed if n not in names]
print('FALTAN:', missing) if missing else print('las obligatorias están todas')
print('MCP de IOL sembrado:', 'IOL_MCP_AUTH_JSON' in names)
" || echo "no pude leer las variables"

echo "--- volumen:"
railway volume --service "$SERVICE" list 2>&1 | head -6

echo "--- últimos logs (sin líneas de sondeo):"
timeout 20 railway logs --service "$SERVICE" 2>&1 | grep -v "getUpdates" | tail -25 | cut -c1-220
