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

SERVICE="${RAILWAY_SERVICE:-proa}"
VERSION="$(git rev-parse --short HEAD)$(git diff --quiet HEAD -- app Dockerfile pyproject.toml uv.lock || echo '+cambios-sin-commit')"
echo "→ Versión a deployar: $VERSION"
railway variables --service "$SERVICE" --skip-deploys --set "PROA_VERSION=$VERSION" >/dev/null \
  || echo "(no pude guardar la versión; el deploy sigue igual)"

echo "→ Subiendo a Railway (2 a 4 minutos)"
railway up --ci --service "$SERVICE"

URL="${PROA_URL:-https://proa-production-62377e06.up.railway.app}"
echo "→ Verificando $URL/health"
for _ in $(seq 1 40); do
  if curl -fsS -m 5 "$URL/health" 2>/dev/null | grep -q "\"version\":\"$VERSION\""; then
    echo "Proa responde con la versión $VERSION: deploy OK"; exit 0
  fi
  sleep 3
done
echo "El deploy subió, pero /health todavía no responde. Revisar con: railway logs"
exit 1
