"""Mira órdenes y actividades recientes del simulador, y prueba estimar una venta por cantidad. Solo lectura.

Uso:  uv run python scripts/probe_orders.py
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
MASK = {"id", "ticket_id", "account", "account_id", "client_id"}


def show(name, call):
    try:
        data = call()
        Path(f"fixtures/raw/{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
        items = data if isinstance(data, list) else [data]
        for item in items[:4]:
            if isinstance(item, dict):
                item = {k: ("***" if k in MASK else v) for k, v in item.items()}
            print(f"✅ {name}: {json.dumps(item, ensure_ascii=False)[:650]}")
    except IOLError as e:
        print(f"❌ {name}: {e}")


R = dict(start_date="2026-12-01", end_date="2026-12-31", country="all", currency="all", state="all")
show("activities_now", lambda: iol.get("/broker/accounts/activities", **R))
show("operations_now", lambda: iol.get("/broker/accounts/activities/operations", **R))
show("estimate_sell_qty", lambda: actions.estimate_order(iol, "GOOGL", "sell", quantity=10))
