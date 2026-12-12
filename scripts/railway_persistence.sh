#!/usr/bin/env bash
# Deja el deploy con memoria: crea el volumen /data si falta y, opcionalmente, le pasa la
# autorización del MCP de IOL que está en esta máquina.
#
# Uso:  bash scripts/railway_persistence.sh            (solo el volumen)
#       bash scripts/railway_persistence.sh --con-mcp  (volumen + autorización del MCP)
#
# OJO con --con-mcp: IOL cambia el refresh token en cada renovación, así que la autorización no
# puede vivir en dos lugares. Después de pasarla, esta máquina deja de usarla.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -z "${RAILWAY_TOKEN:-}" ] && [ -f .env ]; then set -a; source .env; set +a; fi
if [ -z "${RAILWAY_TOKEN:-}" ]; then echo "Falta RAILWAY_TOKEN"; exit 1; fi
export RAILWAY_TOKEN
SERVICE="${RAILWAY_SERVICE:-proa}"

# La CLI falla al crear volúmenes con un token de proyecto: se usa la API (es idempotente).
uv run python scripts/railway_volume.py

if [ "${1:-}" = "--con-mcp" ]; then
  AUTH=".mcp-auth/iol.json"
  if [ ! -f "$AUTH" ]; then echo "No hay autorización del MCP en esta máquina ($AUTH)."; exit 1; fi
  echo "→ Pasando la autorización del MCP de IOL al deploy"
  railway variables --service "$SERVICE" --skip-deploys --set-from-stdin IOL_MCP_AUTH_JSON < "$AUTH" >/dev/null
  mv "$AUTH" ".mcp-auth/pasada-al-deploy.json"
  echo "Listo. En esta máquina el MCP queda sin autorizar (para volver a usarlo: scripts/mcp_login.py)."
fi
