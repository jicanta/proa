"""Arma el snapshot real del simulador y corre los watchers. Solo lectura.

Uso:  uv run python scripts/show_snapshot.py [dias_a_avanzar]
"""

import sys
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app.iol_client import fetch_snapshot  # noqa: E402
from app.iol_rest import IOLRest  # noqa: E402
from app.profile import build_profile  # noqa: E402
from app.snapshot import Currency  # noqa: E402
from app.watchers import ALL  # noqa: E402

snap = fetch_snapshot(IOLRest(), extra_symbols=("GGAL",))
skip = int(sys.argv[1]) if len(sys.argv) > 1 else 0
snap.as_of += timedelta(days=skip)

print(f"as_of={snap.as_of}  dólar MEP={snap.usd_ars:,.0f}")
print(f"efectivo: ARS {snap.cash_available(Currency.ARS):,.0f} · USD {snap.cash_available(Currency.USD):,.0f}")
print(f"posiciones: {[(p.symbol, p.quantity, p.avg_price, p.last_price) for p in snap.positions]}")
print(f"actividades: {[(a.date.isoformat(), a.kind.value, a.currency.value, a.amount) for a in snap.activities]}")
print(f"tasas: {[(r.label, r.tna) for r in snap.rates]}")
print(f"historial: { {s: len(b) for s, b in snap.price_history.items()} }")
profile = build_profile(snap, None)
print(f"perfil: {profile.archetype}")
for check in ALL:
    for e in check(snap, profile):
        print(f"EVENTO {e.kind} [{e.key}] impacto=${e.impact_ars:,.0f}\n   {e.facts}")
