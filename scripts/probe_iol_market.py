"""Segunda prueba (solo lectura): tasas de caución, detalle de activos y barras de 3 años.

Uso:  uv run python scripts/probe_iol_market.py
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app.iol_rest import IOLError, IOLRest  # noqa: E402

iol = IOLRest()
OUT = Path("fixtures/raw")
OUT.mkdir(parents=True, exist_ok=True)


def go(name, path, **params):
    try:
        d = iol.get(path, **params)
        (OUT / f"{name}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
        return d
    except IOLError as e:
        print(f"❌ {name}: {e}")
        return None


q = go("repo_quotes_1d", "/broker/market-data/repos/quotes", term_id=1, currency="ARS")
print("caución 1d:", q[:3] if q else q)
print("tipos AR:", go("asset_types_ar", "/broker/assets/types", country="AR"))
for sym in ["GGAL", "GOOGL", "SPY", "AL30"]:
    print(f"asset {sym}:", go(f"asset_{sym}", f"/broker/assets/{sym}", market="BCBA"))
RANGE = {"from": "2023-12-01 00:00:00", "to": "2026-12-12 23:59:59"}
for sym in ["GGAL", "GOOGL"]:
    b = go(f"bars_{sym.lower()}_3y", f"/broker/market-data/{sym}/bars", market="BCBA", **RANGE)
    if b:
        bars = b["bars"]
        print(f"bars {sym}:", b["total_bars"], bars[0]["datetime"], bars[0]["close"], "→", bars[-1]["datetime"], bars[-1]["close"])
