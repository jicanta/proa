"""Prueba los endpoints de estimación (no operan): caución y orden.

Uso:  uv run python scripts/probe_estimates.py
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
    "caución $1.000.000 a 1 día": lambda: actions.estimate_caucion(iol, 1_000_000),
    "compra GGAL por $500.000": lambda: actions.estimate_order(iol, "GGAL", "buy", notional=500_000),
    "compra GGAL 100 nominales": lambda: actions.estimate_order(iol, "GGAL", "buy", quantity=100),
}.items():
    try:
        print(f"✅ {name}: {json.dumps(call(), ensure_ascii=False)[:600]}")
    except IOLError as e:
        print(f"❌ {name}: {e}")
