"""Convierte respuestas de la API de IOL (simulador) en un `Snapshot`.

Formas verificadas contra el simulador el 12/12/2026 (ver scripts/probe_iol*.py).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from app.iol_rest import IOLError, IOLRest
from app.snapshot import (Activity, ActivityKind, AssetType, Bar, CashBalance, Currency, Position,
                          RateQuote, Snapshot)
from app.universe import BY_SYMBOL

ASSET_TYPES = {
    "ACCIONES": AssetType.ACCION,
    "CEDEARS": AssetType.CEDEAR,
    "ETFS": AssetType.ETF,
    "TIT. PUBLICOS": AssetType.BONO,
    "BONOS": AssetType.BONO,
    "LETRAS": AssetType.LETRA,
    "OBLIGACIONES_NEGOCIABLES": AssetType.ON,
    "OBLIGACIONES NEGOCIABLES": AssetType.ON,
    "FONDOS": AssetType.FCI,
    "FCI": AssetType.FCI,
}
DIVERSIFIED = {"SPY", "QQQ", "DIA", "IWM", "EEM"}  # CEDEARs de ETFs amplios

# Tipos de actividad vistos en el simulador: "Deposit". El resto se mapea por palabra clave.
ACTIVITY_KEYWORDS = [
    ("deposit", ActivityKind.DEPOSITO),
    ("withdraw", ActivityKind.EXTRACCION),
    ("buy", ActivityKind.COMPRA),
    ("compra", ActivityKind.COMPRA),
    ("sell", ActivityKind.VENTA),
    ("venta", ActivityKind.VENTA),
    ("dividend", ActivityKind.DIVIDENDO),
    ("coupon", ActivityKind.RENTA),
    ("interest", ActivityKind.RENTA),
    ("amortiz", ActivityKind.AMORTIZACION),
    ("repo", ActivityKind.CAUCION_COLOCACION),
    ("caucion", ActivityKind.CAUCION_COLOCACION),
    ("subscription", ActivityKind.FCI_SUSCRIPCION),
    ("redemption", ActivityKind.FCI_RESCATE),
]


def _currency(raw: str | None) -> Currency:
    return Currency.USD if raw and ("US" in raw.upper() or raw.upper() == "USD") else Currency.ARS


def _day(raw: str) -> date:
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).date()


def parse_bars(raw: dict[str, Any]) -> list[Bar]:
    """Una barra por día. El simulador manda además muchos ticks del día de hoy: queda el último."""
    by_day: dict[date, float] = {}
    for b in raw.get("bars", []):
        by_day[_day(b["datetime"])] = float(b["close"])
    return [Bar(date=d, close=c) for d, c in sorted(by_day.items())]


def parse_cash(raw: dict[str, Any]) -> list[CashBalance]:
    out = []
    for entry in raw.values():
        out.append(CashBalance(currency=_currency(entry.get("currency")),
                               available=float(entry.get("available", {}).get("t0", 0))))
    return out


def parse_position(raw: dict[str, Any]) -> Position:
    inst = raw["instrument"]
    symbol = inst["symbol"]
    kind = ASSET_TYPES.get(str(inst.get("type") or inst.get("asset_class") or "").upper(), AssetType.OTRO)
    avail = raw.get("availability", {})
    item = BY_SYMBOL.get(symbol)
    return Position(
        symbol=symbol,
        market=inst.get("exchange") or "BCBA",
        asset_type=kind,
        currency=_currency(inst.get("currency")),
        quantity=float(avail.get("quantity_available", 0)) + float(avail.get("quantity_held", 0)),
        avg_price=float(raw["cost_basis"]["average_entry_price"]),
        last_price=float(raw["market_value"]["current_price"]),
        sector=item.sector if item else None,
        country=inst.get("country"),
        is_diversified=kind in (AssetType.FCI, AssetType.ETF) or symbol in DIVERSIFIED,
    )


def parse_activity(raw: dict[str, Any]) -> Activity:
    label = str(raw.get("activity_type", "")).lower()
    kind = next((k for word, k in ACTIVITY_KEYWORDS if word in label), ActivityKind.OTRO)
    return Activity(
        date=_day(raw["trade_date"]),
        kind=kind,
        currency=_currency(raw.get("currency")),
        amount=abs(float(raw.get("net_amount", 0))),
        symbol=raw.get("symbol"),
        quantity=float(raw["qty"]) if raw.get("qty") else None,
        price=float(raw["price"]) if raw.get("price") else None,
    )


def caucion_rate(iol: IOLRest, term_id: int = 1) -> RateQuote | None:
    """Mejor tasa para colocar a 1 día (el `bid` del libro es lo que cobra quien presta)."""
    quotes = iol.get("/broker/market-data/repos/quotes", term_id=term_id, currency="ARS") or []
    rates = [q["bid"]["rate"] for q in quotes if q.get("bid", {}).get("rate")]
    if not rates:
        return None
    return RateQuote(id="caucion_1d", label="Caución a 1 día", tna=max(rates) / 100)


def fetch_bars(iol: IOLRest, symbol: str, years: int = 3, market: str = "BCBA") -> list[Bar]:
    today = date.today()
    raw = iol.get(f"/broker/market-data/{symbol}/bars", market=market,
                  **{"from": f"{today - timedelta(days=365 * years)} 00:00:00", "to": f"{today} 23:59:59"})
    return parse_bars(raw or {})


def usd_ars_rate(iol: IOLRest) -> float:
    """Dólar MEP implícito: AL30 en pesos / AL30D en dólares."""
    try:
        ars = iol.get("/broker/market-data/AL30/quote", market="BCBA", term="T1")["prices"]["current"]
        usd = iol.get("/broker/market-data/AL30D/quote", market="BCBA", term="T1")["prices"]["current"]
        return float(ars) / float(usd)
    except (IOLError, KeyError, TypeError, ZeroDivisionError):
        return 0.0


def fetch_snapshot(iol: IOLRest, extra_symbols: tuple[str, ...] = ()) -> Snapshot:
    """La foto real de la cuenta. `extra_symbols`: historial de precios adicional a las tenencias."""
    today = date.today()
    cash = parse_cash(iol.get("/broker/accounts/AR/balances") or {})
    raw_positions = (iol.get("/broker/accounts/AR/positions", valuation_currency="ARS") or {}).get("positions", [])
    positions = [parse_position(p) for p in raw_positions]
    raw_acts = iol.get("/broker/accounts/activities", start_date=str(today - timedelta(days=365)),
                       end_date=str(today), country="all", currency="all", state="all") or []
    rate = caucion_rate(iol)
    symbols = {p.symbol for p in positions} | set(extra_symbols)
    return Snapshot(
        as_of=today,
        usd_ars=usd_ars_rate(iol),
        positions=positions,
        cash=cash,
        activities=[parse_activity(a) for a in raw_acts],
        price_history={s: fetch_bars(iol, s) for s in symbols},
        rates=[rate] if rate else [],
    )
