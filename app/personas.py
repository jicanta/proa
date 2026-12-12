"""Personas demo: historiales de ejemplo montados sobre PRECIOS REALES del simulador.

La cuenta del simulador arranca vacía (sin historial ni posiciones), así que para mostrar la
personalización usamos dos personas con el mismo activo y conductas opuestas. Lo único
"de ejemplo" es qué compraron y cuándo vendieron; todos los precios y caídas son reales.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from app.market import DropEpisode, find_drop_episodes, price_on
from app.profile import Onboarding
from app.snapshot import Activity, ActivityKind, AssetType, Bar, Currency, Position, Snapshot

MONEY_MOVES = {ActivityKind.DEPOSITO, ActivityKind.EXTRACCION, ActivityKind.DIVIDENDO, ActivityKind.RENTA,
               ActivityKind.AMORTIZACION}
SYMBOL = "GOOGL"
DEFAULT_QTY = 120.0
FIRST_BUY = date(2024, 6, 3)
REBUY_AFTER_BARS = 15  # el nervioso vuelve a entrar unas 3 semanas después de vender
PANIC_DROP = -0.08


@dataclass(frozen=True)
class Persona:
    id: str
    name: str
    blurb: str
    sells_on_drops: bool
    onboarding: Onboarding


PERSONAS = {
    "sofi": Persona("sofi", "Sofi 💎", "Compró GOOGL en 2024 y nunca vendió en una caída.", False,
                    Onboarding(horizonte="largo", ante_caida_20="espero", conocimiento=2, efectivo="money_market")),
    "tomi": Persona("tomi", "Tomi ⚡", "Compró GOOGL en 2024, vende en cada caída y vuelve a entrar después.", True,
                    Onboarding(horizonte="corto", ante_caida_20="vendo", conocimiento=1, efectivo="parado")),
}


def episodes(bars: list[Bar]) -> list[DropEpisode]:
    return [e for e in find_drop_episodes(bars, PANIC_DROP) if e.start >= FIRST_BUY]


def _history(persona: Persona, bars: list[Bar], until: date, qty: float) -> tuple[list[Activity], float, bool]:
    """Movimientos de la persona hasta `until` (sin incluir lo que pase ese día).

    Devuelve (actividades, precio promedio de compra, si hoy tiene la posición).
    """
    def trade(day: date, kind: ActivityKind) -> Activity:
        price = price_on(bars, day) or 0.0
        return Activity(date=day, kind=kind, currency=Currency.ARS, amount=qty * price,
                        symbol=SYMBOL, quantity=qty, price=price)

    first = next((b.date for b in bars if b.date >= FIRST_BUY), bars[0].date)
    acts = [trade(first, ActivityKind.COMPRA)]
    avg, holding = acts[0].price or 0.0, True
    if persona.sells_on_drops:
        dates = [b.date for b in bars]
        for ep in episodes(bars):
            if ep.bottom >= until or not holding:
                continue
            acts.append(trade(ep.bottom, ActivityKind.VENTA))
            holding = False
            i = dates.index(ep.bottom) + REBUY_AFTER_BARS
            if i < len(dates) and dates[i] < until:
                rebuy = trade(dates[i], ActivityKind.COMPRA)
                acts.append(rebuy)
                avg, holding = rebuy.price or avg, True
    return acts, avg, holding


def apply(persona: Persona, real: Snapshot, as_of: date | None = None) -> Snapshot:
    """La cuenta real del simulador vista "como si fuera" de la persona, al día `as_of`."""
    bars = real.price_history.get(SYMBOL, [])
    day = as_of or real.as_of
    held = next((p for p in real.positions if p.symbol == SYMBOL), None)
    qty = held.quantity if held else DEFAULT_QTY

    acts, avg, holding = _history(persona, bars, until=day, qty=qty)
    snap = real.model_copy(deep=True)
    snap.as_of = day
    snap.synthetic = True
    snap.positions = [p for p in snap.positions if p.symbol != SYMBOL]
    if as_of and as_of < real.as_of:
        snap.positions = []  # viaje al pasado: lo que la cuenta real compró hoy todavía no existía
    if holding:
        snap.positions.append(Position(symbol=SYMBOL, asset_type=AssetType.CEDEAR, currency=Currency.ARS,
                                       quantity=qty, avg_price=avg, last_price=price_on(bars, day) or avg,
                                       sector="tecnologia", country="US"))
    # Los movimientos reales en pesos (el depósito inicial) se conservan para plata parada.
    # De la cuenta real se conservan solo los movimientos de plata (el depósito inicial, para plata parada).
    # Sus compras, ventas y cauciones no son de la persona: su historial de operaciones es el de ejemplo.
    snap.activities = [a for a in snap.activities if a.kind in MONEY_MOVES and a.date <= day] + acts
    if as_of and as_of < real.as_of:
        # Viaje al pasado: el depósito del simulador todavía "no pasó". Lo fechamos una semana antes.
        for a in snap.activities:
            if a.kind == ActivityKind.DEPOSITO:
                a.date = min(a.date, day - timedelta(days=7))
    return snap


def replay_candidates(bars: list[Bar], years: int = 2) -> list[DropEpisode]:
    """Caídas reales para reproducir en la demo, de la más fuerte a la más leve."""
    since = bars[-1].date - timedelta(days=365 * years) if bars else date.min
    return sorted((e for e in episodes(bars) if e.start >= since), key=lambda e: e.drop)
