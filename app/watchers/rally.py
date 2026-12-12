"""Anti-euforia: suba fuerte desde la compra (AGENTS.md §2.6)."""

from __future__ import annotations

from app import config
from app.events import AHORA_NO, EXPLICAR, Action, Event, Urgency
from app.profile import Profile
from app.snapshot import CASH_LIKE, Snapshot
from app.universe import suggest_destinations



def _cost_weight(snap: Snapshot, symbol: str) -> float:
    costs = {p.symbol: snap.to_ars(p.cost, p.currency) for p in snap.positions if p.asset_type not in CASH_LIKE}
    total = sum(costs.values())
    return costs.get(symbol, 0) / total if total else 0.0


def check(snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> list[Event]:
    events: list[Event] = []
    # Los pesos se miden sobre los activos con precio de mercado (sin cauciones ni fondos de dinero).
    invested = sum(snap.to_ars(p.value, p.currency) for p in snap.positions if p.asset_type not in CASH_LIKE)
    for p in snap.positions:
        if p.asset_type in CASH_LIKE or p.is_diversified or p.gain_pct < config.RALLY_MIN_GAIN:
            continue
        weight_now = snap.to_ars(p.value, p.currency) / invested if invested else 0
        weight_cost = _cost_weight(snap, p.symbol)
        # Subió pero perdió peso: el resto subió más, no hay euforia que acompañar.
        # (Con un solo activo el peso es 100% antes y después: cuenta como que no perdió.)
        if weight_now < weight_cost - 1e-9:
            continue
        gain_ars = snap.to_ars(p.value - p.cost, p.currency)
        dests = suggest_destinations(snap, profile, exclude=p.symbol)
        events.append(Event(
            kind="anti_euforia", key=f"anti_euforia:{p.symbol}", urgency=Urgency.MEDIA, impact_ars=gain_ars,
            facts={"symbol": p.symbol, "ganancia_pct": round(p.gain_pct, 4), "ganancia_ars": round(gain_ars, 2),
                   "precio_compra": p.avg_price, "precio_hoy": p.last_price,
                   "peso_al_comprar": round(weight_cost, 4), "peso_hoy": round(weight_now, 4),
                   "destinos": [d.__dict__ for d in dests]},
            concept="toma_de_ganancias",
            actions=[Action(id="asegurar", label="Asegurar ganancia"), Action(id="rotar", label="Rotar una parte"),
                     Action(id="tomar_ganancia", label="Pasar a efectivo"), EXPLICAR, AHORA_NO],
        ))
    return events
