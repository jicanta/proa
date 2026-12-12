"""Momentos de calendario (AGENTS.md §2.8): aguinaldo, cierre de trimestre, elecciones, resultados y cobros."""

from __future__ import annotations

from app import calendar_events as cal
from app.events import AHORA_NO, EXPLICAR, Action, Event, Urgency
from app.profile import Profile
from app.snapshot import CASH_LIKE, CalendarItem, Currency, Snapshot
from app.universe import category_of
from app.watchers.idle_cash import _options

CAUCION_MIN = 100_000


def _market(snap: Snapshot):
    return [p for p in snap.positions if p.asset_type not in CASH_LIKE]


def _weight(snap: Snapshot, symbol: str) -> float:
    invested = sum(snap.to_ars(p.value, p.currency) for p in _market(snap))
    value = sum(snap.to_ars(p.value, p.currency) for p in _market(snap) if p.symbol == symbol)
    return value / invested if invested else 0.0


def build(item: CalendarItem, snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> Event | None:
    """El aviso de una fecha, con los números de la cuenta. None si no le toca a esta cartera."""
    days = (item.day - snap.as_of).days
    facts: dict = {"tipo": item.kind, "fecha": item.day.isoformat(), "dias": days, "detalle": item.detail}
    actions: list[Action] = []
    urgency, concept = Urgency.BAJA, None

    if item.kind == "aguinaldo":
        ars = max(0.0, snap.cash_available(Currency.ARS) - reserved_ars)
        facts.update(monto=ars, moneda="ARS", opciones=_options(snap, profile, ars, Currency.ARS),
                     referencias=[{"entidad": r.label, "tna": r.tna} for r in snap.benchmarks])
        if ars >= CAUCION_MIN and facts["opciones"]:
            actions = [Action(id="simular", label="Simular"), Action(id="hacer", label="Hacerlo")]
    elif item.kind == "trimestre":
        market = _market(snap)
        if not market:
            return None
        facts.update(invertido=round(sum(snap.to_ars(p.value, p.currency) for p in market)),
                     efectivo=round(snap.cash_available(Currency.ARS)),
                     posiciones=[{"symbol": p.symbol, "ganancia_pct": round(p.gain_pct, 4)} for p in market[:5]])
    elif item.kind == "elecciones":
        market = _market(snap)
        invested = sum(snap.to_ars(p.value, p.currency) for p in market)
        local = sum(snap.to_ars(p.value, p.currency) for p in market if category_of(p.symbol, p.asset_type) in ("argentina", "renta_fija"))
        if not invested:
            return None
        facts.update(peso_argentina=round(local / invested, 4))
    elif item.kind in ("resultados", "cobro"):
        position = next((p for p in _market(snap) if p.symbol == item.symbol), None)
        if position is None:
            return None
        facts.update(symbol=item.symbol, peso=round(_weight(snap, item.symbol), 4), precio_hoy=position.last_price)
        if item.kind == "resultados":
            urgency, concept = Urgency.MEDIA, "resultados"
            actions = [Action(id="proteger", label="Proteger (stop loss)")]
    else:
        return None
    return Event(kind="calendario", key=f"calendario:{cal.item_key(item)}", urgency=urgency, facts=facts,
                 concept=concept, actions=actions + [EXPLICAR, AHORA_NO])


def check(snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> list[Event]:
    events: list[Event] = []
    for item in cal.upcoming(snap.as_of, snap.calendar, days=max(cal.LEAD_DAYS.values())):
        if 0 <= (item.day - snap.as_of).days <= cal.LEAD_DAYS.get(item.kind, 0):
            event = build(item, snap, profile, reserved_ars)
            if event:
                events.append(event)
    return events
