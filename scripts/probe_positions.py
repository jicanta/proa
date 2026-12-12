"""Muestra las posiciones crudas del simulador (para mapear tipos nuevos). Solo lectura."""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app.iol_rest import IOLRest  # noqa: E402

raw = IOLRest().get("/broker/accounts/AR/positions", valuation_currency="ARS")
Path("fixtures/raw/positions_now.json").write_text(json.dumps(raw, indent=1, ensure_ascii=False))
for p in raw.get("positions", []):
    print(json.dumps({k: p[k] for k in ("instrument", "availability", "cost_basis", "market_value", "maturity_date") if k in p}, ensure_ascii=False)[:700])
