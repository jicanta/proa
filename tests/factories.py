"""Constructores de snapshots para tests. Datos sintéticos, a propósito."""

from datetime import date, timedelta

from app.snapshot import (Activity, ActivityKind, AssetType, Bar, CashBalance, Currency, Position,
                          RateQuote, Snapshot)

TODAY = date(2026, 12, 11)  # viernes
RATES = [RateQuote(id="caucion_1d", label="Caución a 1 día", tna=0.30),
         RateQuote(id="fci_mm", label="FCI money market", tna=0.27)]


def bars(closes: list[float], end: date = TODAY) -> list[Bar]:
    """Una barra por día hábil terminando en `end`."""
    out, d = [], end
    for c in reversed(closes):
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        out.append(Bar(date=d, close=c))
        d -= timedelta(days=1)
    return list(reversed(out))


def flat(n: int, price: float = 100.0, wiggle: float = 0.01) -> list[float]:
    """Serie casi plana con volatilidad baja y determinística."""
    return [price * (1 + wiggle * (1 if i % 2 else -1)) for i in range(n)]


def snap(ars=0.0, usd=0.0, positions=(), activities=(), history=None, as_of=TODAY) -> Snapshot:
    return Snapshot(as_of=as_of, usd_ars=1000.0,
                    cash=[CashBalance(currency=Currency.ARS, available=ars),
                          CashBalance(currency=Currency.USD, available=usd)],
                    positions=list(positions), activities=list(activities),
                    price_history=history or {}, rates=RATES, synthetic=True)


def pos(symbol, qty, avg, last, asset_type=AssetType.ACCION, **kw) -> Position:
    return Position(symbol=symbol, asset_type=asset_type, currency=Currency.ARS,
                    quantity=qty, avg_price=avg, last_price=last, **kw)


def act(days_ago: int, kind: ActivityKind, amount: float, currency=Currency.ARS, symbol=None) -> Activity:
    return Activity(date=TODAY - timedelta(days=days_ago), kind=kind, currency=currency,
                    amount=amount, symbol=symbol)
