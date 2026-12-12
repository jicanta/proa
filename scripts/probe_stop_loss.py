"""Prueba en el SIMULADOR el stop loss por MCP: lo crea 15% abajo, lo lista y lo borra.

Uso:  uv run python scripts/probe_stop_loss.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import iol_mcp  # noqa: E402

quote = json.loads(iol_mcp.call_tool("get_asset_quote", {"symbol": "GOOGL", "market": "BCBA", "term": "t1"}))
print("cotización:", json.dumps(quote, ensure_ascii=False)[:300])
price = float(quote.get("trade", {}).get("lot_price", {}).get("value") or 0)
if not price:
    sys.exit("No encontré el precio en la respuesta: ajustar el campo.")
trigger = round(round(price * 0.85 / 0.05) * 0.05, 2)  # IOL exige múltiplos de $0,05
for args in ({"asset": "GOOGL", "market": "BCBA", "type": "stop_loss", "trigger_price": trigger, "quantity": 10},
             {"asset": "GOOGL", "market": "BCBA", "type": "stop_loss", "trigger_price": trigger, "quantity": 10, "settlement_term": "t1"}):
    try:
        print("creado:", iol_mcp.call_tool("create_stop_loss_or_take_profit", args)[:400])
        break
    except iol_mcp.McpError as e:
        print("falló con", sorted(args), "→", str(e)[:300])
listing = iol_mcp.call_tool("get_stop_loss_and_take_profit")
print("listado:", listing[:500])
try:
    for item in json.loads(listing) if listing.strip().startswith("[") else json.loads(listing).get("items", []):
        alert_id = item.get("id") or item.get("alert_id")
        if alert_id and "GOOGL" in json.dumps(item):
            print("borrado:", iol_mcp.call_tool("delete_stop_loss_or_take_profit", {"alert_id": int(alert_id), "rationale": "prueba técnica"})[:200])
except (ValueError, AttributeError) as e:
    print("no pude interpretar el listado:", e)
