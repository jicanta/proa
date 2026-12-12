"""Usuario inactivo (AGENTS.md §2.8): alguien que venía operando seguido y lleva un mes sin operar.

No le avisa al que nunca operó seguido: para un holder, un mes sin operar no es un bache.
"""

from __future__ import annotations

from datetime import timedelta

from app.events import AHORA_NO, EXPLICAR, Action, Event, Urgency
from app.market import price_on
from app.profile import Profile
from app.snapshot import CASH_LIKE, INVESTMENTS, ActivityKind, Currency, Snapshot
from app.watchers.idle_cash import _options

INACTIVE_DAYS = 30  # un mes entero sin operar
ACTIVE_MIN_OPS = 3  # "venía operando seguido": al menos 3 operaciones en los 6 meses previos
OPERATIONS = INVESTMENTS | {ActivityKind.VENTA, ActivityKind.FCI_RESCATE}
CAUCION_MIN = 100_000


def days_inactive(snap: Snapshot) -> int | None:
    dates = [a.date for a in snap.activities if a.kind in OPERATIONS and a.date <= snap.as_of]
    return (snap.as_of - max(dates)).days if dates else None


def check(snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> list[Event]:
    ops = sorted(a.date for a in snap.activities if a.kind in OPERATIONS and a.date <= snap.as_of)
    if not ops:
        return []
    last = ops[-1]
    days = (snap.as_of - last).days
    before = [d for d in ops if d >= last - timedelta(days=180)]
    if days < INACTIVE_DAYS or len(before) < ACTIVE_MIN_OPS:
        return []

    # Mientras no miraba: cuánto cambió lo que tiene invertido desde su última operación.
    then = now = 0.0
    detail = []
    for p in snap.positions:
        if p.asset_type in CASH_LIKE:
            continue
        old = price_on(snap.history(p.symbol), last)
        if not old:
            continue
        then += snap.to_ars(p.units * old, p.currency)
        now += snap.to_ars(p.value, p.currency)
        detail.append({"symbol": p.symbol, "cambio_pct": round(p.last_price / old - 1, 4)})
    ars = max(0.0, snap.cash_available(Currency.ARS) - reserved_ars)
    facts = {"dias": days, "ultima_operacion": last.isoformat(), "operaciones_previas": len(before),
             "invertido": round(now), "cambio_ars": round(now - then), "cambio_pct": round(now / then - 1, 4) if then else 0.0,
             "posiciones": detail[:4], "monto": ars, "moneda": "ARS", "opciones": _options(snap, profile, ars, Currency.ARS)}
    actions = [Action(id="simular", label="Simular"), Action(id="hacer", label="Hacerlo")] if ars >= CAUCION_MIN and facts["opciones"] else []
    return [Event(kind="inactividad", key=f"inactividad:{last.isoformat()}", urgency=Urgency.BAJA,
                  impact_ars=abs(now - then), facts=facts, actions=actions + [EXPLICAR, AHORA_NO])]
