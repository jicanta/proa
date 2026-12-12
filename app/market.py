"""Cálculos sobre historial de precios. Puro y determinístico: acá salen los números."""

from __future__ import annotations

import statistics
from dataclasses import dataclass
from datetime import date

from app.snapshot import Bar


def daily_returns(bars: list[Bar]) -> list[float]:
    return [b.close / a.close - 1 for a, b in zip(bars, bars[1:]) if a.close]


def daily_volatility(bars: list[Bar], lookback: int = 250) -> float:
    rets = daily_returns(bars[-(lookback + 1):])
    return statistics.pstdev(rets) if len(rets) > 1 else 0.0


def recent_drop(bars: list[Bar], window: int = 5) -> tuple[float, Bar | None]:
    """Peor variación desde algún cierre de las últimas `window` ruedas hasta hoy.

    Devuelve (variación, barra de referencia). -0.09 = cayó 9%.
    """
    if len(bars) < 2:
        return 0.0, None
    last = bars[-1]
    worst, ref = 0.0, None
    for b in bars[-(window + 1):-1]:
        change = last.close / b.close - 1
        if change < worst:
            worst, ref = change, b
    return worst, ref


@dataclass
class DropEpisode:
    start: date  # cierre previo a la caída
    bottom: date
    drop: float  # negativa
    pre_price: float
    recovered: bool
    days_to_recover: int | None  # días corridos desde `start` hasta volver al precio previo


def find_drop_episodes(
    bars: list[Bar],
    min_drop: float,
    window: int = 5,
    recovery_horizon: int = 180,
    cooldown: int = 20,
) -> list[DropEpisode]:
    """Caídas de al menos `min_drop` (ej. -0.08) en `window` ruedas, sin solaparse."""
    episodes: list[DropEpisode] = []
    i = window
    while i < len(bars):
        ref = bars[i - window]
        if bars[i].close / ref.close - 1 > min_drop:
            i += 1
            continue
        # fondo: seguimos mientras siga bajando, hasta `window` ruedas más
        j = i
        while j + 1 < len(bars) and bars[j + 1].close < bars[j].close and j + 1 - i < window:
            j += 1
        recovered, days = False, None
        for k in range(j + 1, min(len(bars), j + 1 + recovery_horizon)):
            if bars[k].close >= ref.close:
                recovered, days = True, (bars[k].date - ref.date).days
                break
        episodes.append(
            DropEpisode(
                start=ref.date,
                bottom=bars[j].date,
                drop=bars[j].close / ref.close - 1,
                pre_price=ref.close,
                recovered=recovered,
                days_to_recover=days,
            )
        )
        i = j + cooldown
    return episodes


def price_on(bars: list[Bar], day: date) -> float | None:
    """Último cierre en o antes de `day`."""
    prev = [b for b in bars if b.date <= day]
    return prev[-1].close if prev else None
