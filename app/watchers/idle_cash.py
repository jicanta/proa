"""Plata parada (AGENTS.md §2.3)."""

from __future__ import annotations

from app import config
from app.events import AHORA_NO, EXPLICAR, Action, Event, Urgency
from app.profile import Profile
from app.snapshot import INTERNAL_INFLOWS, INVESTMENTS, Currency, Snapshot, business_days_between


def threshold_ars(snap: Snapshot) -> float:
    return max(config.IDLE_PCT_OF_ACCOUNT * snap.total_value_ars(), config.IDLE_MIN_ARS)


def _options(snap: Snapshot, profile: Profile, amount: float, currency: Currency) -> list[dict]:
    """Alternativas con tasa real del día, ordenadas según el perfil."""
    opts = [
        {"id": r.id, "label": r.label, "tna": r.tna,
         "ganancia_mensual": round(amount * r.tna / 12, 2)}
        for r in snap.rates if r.currency == currency
    ]
    # Más preferencia por liquidez → primero lo que se puede sacar en el momento (FCI MM).
    prefer_fci = profile.liquidez >= 50
    opts.sort(key=lambda o: (o["id"].startswith("fci") != prefer_fci, -o["tna"]))
    return opts


def _usd_idle(snap: Snapshot) -> float:
    """USD que entraron por flujos internos de IOL desde la última inversión en USD (tope: saldo)."""
    usd = sorted((a for a in snap.activities if a.currency == Currency.USD), key=lambda a: a.date)
    last_invest = max((a.date for a in usd if a.kind in INVESTMENTS), default=None)
    inflows = sum(a.amount for a in usd if a.kind in INTERNAL_INFLOWS and (last_invest is None or a.date > last_invest))
    return min(inflows, snap.cash_available(Currency.USD))


def check(snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> list[Event]:
    events: list[Event] = []
    actions = [EXPLICAR, Action(id="simular", label="Simular"), Action(id="hacer", label="Hacerlo"), AHORA_NO]

    ars = max(0.0, snap.cash_available(Currency.ARS) - reserved_ars)
    last = snap.last_cash_movement(Currency.ARS)
    idle_bd = business_days_between(last, snap.as_of) if last else 999
    idle_days = (snap.as_of - last).days if last else 999
    umbral = threshold_ars(snap)
    perdida = ars * config.INFLACION_MENSUAL

    if ars >= umbral and idle_bd >= config.IDLE_MIN_BUSINESS_DAYS:
        events.append(Event(
            kind="plata_parada", key="plata_parada:ARS", urgency=Urgency.BAJA, impact_ars=perdida,
            facts={"tipo": "principal", "monto": ars, "moneda": "ARS", "dias_habiles": idle_bd,
                   "inflacion_mensual": config.INFLACION_MENSUAL, "perdida_mensual": round(perdida, 2),
                   "umbral": umbral, "opciones": _options(snap, profile, ars, Currency.ARS),
                   "referencias": [{"entidad": r.label, "tna": r.tna} for r in snap.benchmarks]},
            concept="inflacion_y_tasa", actions=actions,
        ))
    elif config.IDLE_SOFT_FLOOR_ARS <= ars < umbral and idle_days >= config.IDLE_SOFT_DAYS:
        events.append(Event(
            kind="plata_parada", key="plata_parada:ARS:suave", urgency=Urgency.BAJA, impact_ars=perdida,
            facts={"tipo": "suave", "monto": ars, "moneda": "ARS", "dias": idle_days,
                   "perdida_mensual": round(perdida, 2), "opciones": _options(snap, profile, ars, Currency.ARS)},
            concept="inflacion_y_tasa", actions=actions,
        ))

    usd = _usd_idle(snap)
    if usd > 0 and snap.to_ars(usd, Currency.USD) >= umbral:
        events.append(Event(
            kind="plata_parada", key="plata_parada:USD", urgency=Urgency.BAJA,
            impact_ars=snap.to_ars(usd, Currency.USD) * 0.04 / 12,  # costo de oportunidad aprox. (4% anual)
            facts={"tipo": "usd_flujos_internos", "monto": usd, "moneda": "USD",
                   "opciones": _options(snap, profile, usd, Currency.USD)},
            concept="costo_de_oportunidad", actions=actions,
        ))
    return events
