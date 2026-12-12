"""Verifica en el SIMULADOR: estimar una venta por monto y colocar la caución mínima ($100.000 a 1 día).

Uso:  PROA_TRADING=simulador uv run python scripts/probe_operations.py
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app import actions  # noqa: E402
from app.iol_rest import IOLError, IOLRest  # noqa: E402

iol = IOLRest()
for name, call in {
    "estimar venta GOOGL por $200.000": lambda: actions.estimate_order(iol, "GOOGL", "sell", notional=200_000),
    "estimar compra SPY por $200.000": lambda: actions.estimate_order(iol, "SPY", "buy", notional=200_000),
    "COLOCAR caución $100.000 a 1 día": lambda: actions.place_caucion(iol, 100_000),
}.items():
    try:
        print(f"✅ {name}: {json.dumps(call(), ensure_ascii=False)[:500]}")
    except IOLError as e:
        print(f"❌ {name}: {e}")
print("efectivo ARS:", iol.get("/broker/accounts/AR/balances")["ars"]["available"])
acts = iol.get("/broker/accounts/activities", start_date="2026-12-01", end_date="2026-12-31", country="all", currency="all", state="all")
for a in acts:
    print("actividad:", a.get("activity_type"), a.get("status"), a.get("currency"), a.get("net_amount"), a.get("symbol"), a.get("trade_date", "")[:16])
