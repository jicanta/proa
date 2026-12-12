"""Muestra qué ve cada persona demo: perfil, caída real reproducida y suba. Sin red (usa fixtures/raw).

Uso:  uv run python scripts/try_personas.py   (antes: scripts/probe_iol_market.py)
"""

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import personas  # noqa: E402
from app.iol_client import parse_bars  # noqa: E402
from app.profile import build_profile  # noqa: E402
from app.snapshot import Activity, ActivityKind, CashBalance, Currency, RateQuote, Snapshot  # noqa: E402
from app.watchers import drawdown, rally  # noqa: E402
from app.writer import render, render_profile  # noqa: E402

bars = parse_bars(json.load(open("fixtures/raw/bars_googl_3y.json")))
today = bars[-1].date
real = Snapshot(as_of=today, usd_ars=1631, cash=[CashBalance(currency=Currency.ARS, available=10_000_000)],
                activities=[Activity(date=today, kind=ActivityKind.DEPOSITO, currency=Currency.ARS, amount=10_000_000)],
                price_history={"GOOGL": bars}, rates=[RateQuote(id="caucion_1d", label="Caución a 1 día", tna=0.2)])
cands = personas.replay_candidates(bars)
print("caídas reales (2 años):", [(e.bottom.isoformat(), f"{e.drop:.1%}") for e in cands])
day = cands[0].bottom
for persona in personas.PERSONAS.values():
    now = personas.apply(persona, real)
    prof = build_profile(now, persona.onboarding)
    print(f"\n######## {persona.name}: {prof.archetype} | temp {prof.temperamento:.0f} riesgo {prof.riesgo:.0f} "
          f"rot {prof.rotacion:.0f} liq {prof.liquidez:.0f} con {prof.conocimiento:.1f}")
    print(render_profile(prof))
    past = personas.apply(persona, real, as_of=day)
    prof_past = build_profile(past, persona.onboarding)
    for kind, events, p in (("CAÍDA reproducida " + str(day), drawdown.check(past, prof_past), prof_past),
                            ("SUBA hoy", rally.check(now, prof), prof)):
        print(f"--- {kind} → {len(events)} evento(s)")
        for e in events:
            print(render(e, p, seen=[]))
            print("   botones:", [a.label for a in e.actions])
