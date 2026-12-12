#!/usr/bin/env bash
# Redeploya Proa en Railway desde cualquier máquina, con un token de proyecto.
#
# El dueño del proyecto crea el token en Railway: proyecto → Settings → Tokens → New Token
# (entorno "production"). Se guarda como RAILWAY_TOKEN en el archivo de entorno local, que git ignora.
#
# Uso:  bash scripts/redeploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -z "${RAILWAY_TOKEN:-}" ] && [ -f .env ]; then
  set -a; source .env; set +a
fi
if [ -z "${RAILWAY_TOKEN:-}" ]; then
  echo "Falta RAILWAY_TOKEN. Pedile al dueño del proyecto un token (Settings → Tokens) y agregalo al archivo de entorno."
  exit 1
fi
export RAILWAY_TOKEN

echo "→ Tests antes de subir"
uv run pytest -q

echo "→ Subiendo a Railway (2 a 4 minutos)"
railway up --ci --service "${RAILWAY_SERVICE:-proa}"

URL="${PROA_URL:-https://proa-production-62377e06.up.railway.app}"
echo "→ Verificando $URL/health"
for _ in $(seq 1 20); do
  if curl -fsS -m 5 "$URL/health" >/dev/null 2>&1; then echo "Proa responde: deploy OK"; exit 0; fi
  sleep 3
done
echo "El deploy subió, pero /health todavía no responde. Revisar con: railway logs"
exit 1
