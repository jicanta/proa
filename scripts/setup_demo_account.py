"""Prepara la cuenta del SIMULADOR para la demo: compra GOOGL si no hay (para poder vender o rotar).

Uso:  PROA_TRADING=simulador uv run python scripts/setup_demo_account.py
Opera solo contra el simulador (API de IOL). Nunca usar la web de IOL: ahí es plata real.
"""

import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app import actions, personas  # noqa: E402
from app.iol_client import parse_position  # noqa: E402
from app.iol_rest import IOLError, IOLRest  # noqa: E402

iol = IOLRest()


def positions():
    raw = (iol.get("/broker/accounts/AR/positions", valuation_currency="ARS") or {}).get("positions", [])
    Path("fixtures/raw").mkdir(parents=True, exist_ok=True)
    Path("fixtures/raw/positions_after.json").write_text(json.dumps(raw, indent=1, ensure_ascii=False))
    return [parse_position(p) for p in raw]


held = {p.symbol: p for p in positions()}
if personas.SYMBOL in held:
    print(f"Ya hay {held[personas.SYMBOL].quantity:g} {personas.SYMBOL} en la cuenta: no compro nada.")
else:
    price = float(iol.get(f"/broker/market-data/{personas.SYMBOL}/quote", market="BCBA", term="T1")["prices"]["current"])
    notional = round(personas.DEFAULT_QTY * price, 2)
    print(f"Precio {personas.SYMBOL}: {price} → compro por ${notional:,.0f}")
    print("estimación:", json.dumps(actions.estimate_order(iol, personas.SYMBOL, "buy", notional=notional), ensure_ascii=False))
    try:
        result = actions.place_order(iol, personas.SYMBOL, "buy", notional=notional)
        print("orden:", json.dumps(result, ensure_ascii=False)[:500])
    except IOLError as e:
        sys.exit(f"❌ la orden falló: {e}")
    for _ in range(6):
        time.sleep(2)
        held = {p.symbol: p for p in positions()}
        if personas.SYMBOL in held:
            break

for p in held.values():
    print(f"posición: {p.symbol} x{p.quantity:g} · compra {p.avg_price} · hoy {p.last_price} · tipo {p.asset_type.value}")
bal = iol.get("/broker/accounts/AR/balances")
print("efectivo ARS disponible:", bal["ars"]["available"])
