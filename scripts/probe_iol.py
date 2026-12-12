"""Prueba la conexión con el simulador de IOL y guarda las respuestas crudas.

Uso:  uv run python scripts/probe_iol.py
Guarda en fixtures/raw/ (ignorado por git) y muestra solo la forma de cada respuesta,
para mapearla al contrato de app/snapshot.py. No imprime tokens ni credenciales.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app.iol_rest import IOLError, IOLRest  # noqa: E402

OUT = Path("fixtures/raw")
OUT.mkdir(parents=True, exist_ok=True)

today = date.today()
start = (today - timedelta(days=365)).isoformat()
since = (today - timedelta(days=30)).strftime("%Y-%m-%d 00:00:00")
now = today.strftime("%Y-%m-%d 23:59:59")

CALLS = {
    "balances_ar": ("/broker/accounts/AR/balances", {}),
    "balances_us": ("/broker/accounts/US/balances", {}),
    "positions_ar": ("/broker/accounts/AR/positions", {"valuation_currency": "ARS"}),
    "activities": ("/broker/accounts/activities", {"start_date": start, "end_date": today.isoformat(),
                                                    "country": "all", "currency": "all", "state": "all"}),
    "repo_terms": ("/broker/market-data/repos/terms", {"currency": "ARS"}),
    "quote_ggal": ("/broker/market-data/GGAL/quote", {"market": "BCBA", "term": "T1"}),
    "bars_ggal": ("/broker/market-data/GGAL/bars", {"market": "BCBA", "from": since, "to": now}),
}


def shape(x, depth=0):
    if depth > 2:
        return "…"
    if isinstance(x, dict):
        return {k: shape(v, depth + 1) for k, v in list(x.items())[:15]}
    if isinstance(x, list):
        return [f"{len(x)} items", shape(x[0], depth + 1)] if x else []
    return type(x).__name__


iol = IOLRest()
try:
    iol.token()
    print("✅ auth OK")
except IOLError as e:
    sys.exit(f"❌ {e}  (¿usuario/contraseña? ¿2FA?)")

for name, (path, params) in CALLS.items():
    try:
        data = iol.get(path, **params)
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
        print(f"✅ {name}: {json.dumps(shape(data), ensure_ascii=False)[:400]}")
    except IOLError as e:
        print(f"❌ {name}: {e}")
