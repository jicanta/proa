"""Antipánico (AGENTS.md §2.7)."""

from __future__ import annotations

from datetime import timedelta

from app import config
from app.events import AHORA_NO, EXPLICAR, Action, Event, Urgency
from app.market import daily_volatility, find_drop_episodes, price_on, recent_drop
from app.profile import Profile
from app.snapshot import CASH_LIKE, ActivityKind, Currency, Snapshot



def threshold(profile: Profile, vol: float) -> float:
    """Nervioso → avisa antes (≈ -5%). Holder → solo caídas grandes (≈ -15%). Escala por volatilidad."""
    t = profile.temperamento / 100
    base = config.DRAWDOWN_NERVIOSO + t * (config.DRAWDOWN_HOLDER - config.DRAWDOWN_NERVIOSO)
    scale = min(2.0, max(0.5, vol / config.VOL_REF_DIARIA)) if vol else 1.0
    return base * scale


def _actions(profile: Profile, has_cash: bool) -> list[Action]:
    """Las mismas opciones para cualquier usuario, en el mismo orden.

    El perfil cambia cuándo se avisa y cómo se cuenta, no qué se ofrece: ajustar las opciones a cada
    cliente las acercaría a una recomendación personalizada (RG CNV 1002/2024).
    """
    options = [Action(id="mantener", label="Mantener"), Action(id="proteger", label="Proteger (stop loss)")]
    if has_cash:
        options.append(Action(id="comprar_mas", label="Comprar más"))
    options.append(Action(id="vender_parte", label="Vender una parte"))
    return options + [EXPLICAR, AHORA_NO]


def check(snap: Snapshot, profile: Profile, reserved_ars: float = 0.0) -> list[Event]:
    events: list[Event] = []
    total = snap.total_value_ars()
    has_cash = snap.cash_available(Currency.ARS) + reserved_ars > 0
    invested = sum(snap.to_ars(q.value, q.currency) for q in snap.positions if q.asset_type not in CASH_LIKE)
    for p in snap.positions:
        if p.asset_type in CASH_LIKE:
            continue
        bars = snap.history(p.symbol)
        if len(bars) < 30:
            continue
        drop, ref = recent_drop(bars, config.DRAWDOWN_WINDOW)
        vol = daily_volatility(bars[:-config.DRAWDOWN_WINDOW])
        if ref is None:
            continue
        # Dos umbrales. El del perfil decide el aviso de caída. Si la caída no llega a ese umbral pero sí
        # al más sensible, a quien suele aguantar (temperamento alto) se le manda igual un aviso distinto,
        # centrado en el dato del precio. No dice si conviene comprar: informa a cuánto cotiza.
        scale = min(2.0, max(0.5, vol / config.VOL_REF_DIARIA)) if vol else 1.0
        if drop > config.DRAWDOWN_NERVIOSO * scale:
            continue
        enfoque = "calma" if drop <= threshold(profile, vol) else "precio"
        if enfoque == "precio" and profile.temperamento < 60:
            continue

        # historia del activo: caídas parecidas antes de esta
        similar = min(-0.08, drop / 2)  # "caídas parecidas": de al menos la mitad de esta, y de más de 8%
        past = [e for e in find_drop_episodes(bars[:-config.DRAWDOWN_WINDOW - 1], min_drop=similar)
                if e.start >= snap.as_of - timedelta(days=3 * 365)]
        recovered = [e for e in past if e.recovered]
        avg_days = round(sum(e.days_to_recover for e in recovered) / len(recovered)) if recovered else None

        # historia propia: caídas parecidas que vivió con este activo
        propias = []
        for e in past:
            bought_before = any(a.symbol == p.symbol and a.kind == ActivityKind.COMPRA and a.date <= e.start
                                for a in snap.activities)
            if not bought_before:
                continue
            sold = any(a.symbol == p.symbol and a.kind == ActivityKind.VENTA
                       and e.start <= a.date <= e.bottom + timedelta(days=10) for a in snap.activities)
            now = price_on(bars, snap.as_of)
            propias.append({"fecha": e.start.isoformat(), "caida": round(e.drop, 4), "vendio": sold,
                            "variacion_desde_entonces": round(now / e.pre_price - 1, 4) if now else None})

        loss_ars = snap.to_ars(p.units * (ref.close - bars[-1].close), p.currency)
        events.append(Event(
            kind="antipanico", key=f"antipanico:{p.symbol}:{ref.date.isoformat()}",
            urgency=Urgency.ALTA if enfoque == "calma" else Urgency.MEDIA,
            impact_ars=loss_ars,
            facts={"enfoque": enfoque, "symbol": p.symbol, "caida": round(drop, 4), "desde": ref.date.isoformat(),
                   "precio_compra": p.avg_price, "ganancia_desde_compra": round(p.gain_pct, 4),
                   "peso": round(snap.to_ars(p.value, p.currency) / invested, 4) if invested else None,
                   "precio_antes": ref.close, "precio_hoy": bars[-1].close,
                   "perdida_ars": round(loss_ars, 2),
                   "impacto_cartera": round(loss_ars / (total + loss_ars), 4) if total else None,
                   "caidas_parecidas_3a": len(past), "umbral_parecidas": round(similar, 4), "recuperadas": len(recovered),
                   "dias_promedio_recuperacion": avg_days, "historia_propia": propias,
                   "umbral_usado": round(threshold(profile, vol), 4)},
            concept="volatilidad" if enfoque == "calma" else None, actions=_actions(profile, has_cash),
        ))
    return events
