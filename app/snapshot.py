"""Contrato del snapshot: la foto de la cuenta que consumen los watchers.

Integración (MCP/REST) produce un `Snapshot`; watchers, perfil y demo solo leen esto.
Si cambia un campo, se cambia acá primero y se avisa al equipo.
"""

from __future__ import annotations

from datetime import date, timedelta
from enum import StrEnum

from pydantic import BaseModel, Field


class Currency(StrEnum):
    ARS = "ARS"
    USD = "USD"


class AssetType(StrEnum):
    ACCION = "accion"
    CEDEAR = "cedear"
    ETF = "etf"
    BONO = "bono"
    ON = "on"
    LETRA = "letra"
    FCI = "fci"
    CAUCION = "caucion"
    OTRO = "otro"


# Posiciones que son "efectivo que rinde": no tienen precio de mercado que suba o baje.
CASH_LIKE = {AssetType.FCI, AssetType.CAUCION, AssetType.LETRA}


RENTA_VARIABLE = {AssetType.ACCION, AssetType.CEDEAR, AssetType.ETF}


class ActivityKind(StrEnum):
    DEPOSITO = "deposito"
    EXTRACCION = "extraccion"
    COMPRA = "compra"
    VENTA = "venta"
    DIVIDENDO = "dividendo"
    RENTA = "renta"
    AMORTIZACION = "amortizacion"
    CAUCION_COLOCACION = "caucion_colocacion"
    CAUCION_VENCIMIENTO = "caucion_vencimiento"
    FCI_SUSCRIPCION = "fci_suscripcion"
    FCI_RESCATE = "fci_rescate"
    OTRO = "otro"


# Plata que entra a la cuenta desde adentro de IOL (no es un depósito externo).
INTERNAL_INFLOWS = {
    ActivityKind.VENTA,
    ActivityKind.DIVIDENDO,
    ActivityKind.RENTA,
    ActivityKind.AMORTIZACION,
    ActivityKind.CAUCION_VENCIMIENTO,
    ActivityKind.FCI_RESCATE,
}
# Movimientos que invierten saldo.
INVESTMENTS = {
    ActivityKind.COMPRA,
    ActivityKind.CAUCION_COLOCACION,
    ActivityKind.FCI_SUSCRIPCION,
}


class Position(BaseModel):
    symbol: str
    market: str = "BCBA"
    asset_type: AssetType
    currency: Currency
    quantity: float
    avg_price: float  # precio promedio de compra, en `currency`
    last_price: float  # en `currency`
    sector: str | None = None
    country: str | None = None
    is_diversified: bool = False  # FCI o ETF amplio: no cuenta como concentración
    lot_size: float = 1.0  # los bonos cotizan cada 100 nominales: valor = cantidad × precio / 100

    @property
    def units(self) -> float:
        """Cantidad en unidades de precio (nominales / lote)."""
        return self.quantity / (self.lot_size or 1.0)

    @property
    def value(self) -> float:
        return self.units * self.last_price

    @property
    def cost(self) -> float:
        return self.units * self.avg_price

    @property
    def gain_pct(self) -> float:
        return self.last_price / self.avg_price - 1 if self.avg_price else 0.0


class CashBalance(BaseModel):
    currency: Currency
    available: float


class Activity(BaseModel):
    date: date
    kind: ActivityKind
    currency: Currency
    amount: float  # siempre positivo; la dirección la da `kind`
    symbol: str | None = None
    quantity: float | None = None
    price: float | None = None


class Bar(BaseModel):
    date: date
    close: float


class RateQuote(BaseModel):
    """Tasa de una alternativa para poner plata a rendir (caución, FCI money market...)."""

    id: str  # "caucion_1d", "fci_mm"
    label: str  # texto para el usuario
    tna: float  # tasa nominal anual, 0.30 = 30%
    currency: Currency = Currency.ARS


class CalendarItem(BaseModel):
    """Una fecha que importa para la cartera (resultados de una empresa, un cobro) o para todos (aguinaldo)."""

    day: date
    kind: str  # "aguinaldo", "trimestre", "elecciones", "resultados", "cobro"
    symbol: str | None = None
    detail: str | None = None  # "segunda", "fecha estimada", "pago", "ex-dividendo", "generales"...


class Snapshot(BaseModel):
    as_of: date
    usd_ars: float  # tipo de cambio para valuar todo en pesos
    positions: list[Position] = Field(default_factory=list)
    cash: list[CashBalance] = Field(default_factory=list)
    activities: list[Activity] = Field(default_factory=list)
    price_history: dict[str, list[Bar]] = Field(default_factory=dict)
    rates: list[RateQuote] = Field(default_factory=list)
    benchmarks: list[RateQuote] = Field(default_factory=list)  # tasas de referencia fuera de IOL
    calendar: list[CalendarItem] = Field(default_factory=list)  # fechas de la cartera (resultados, cobros)
    synthetic: bool = False  # True si los datos no vienen de una cuenta real

    # --- helpers de lectura ---------------------------------------------------

    def to_ars(self, amount: float, currency: Currency) -> float:
        return amount * self.usd_ars if currency == Currency.USD else amount

    def cash_available(self, currency: Currency) -> float:
        return sum(c.available for c in self.cash if c.currency == currency)

    def total_value_ars(self) -> float:
        positions = sum(self.to_ars(p.value, p.currency) for p in self.positions)
        cash = sum(self.to_ars(c.available, c.currency) for c in self.cash)
        return positions + cash

    def position_weight(self, p: Position) -> float:
        total = self.total_value_ars()
        return self.to_ars(p.value, p.currency) / total if total else 0.0

    def history(self, symbol: str) -> list[Bar]:
        """Historial de precios hasta `as_of` inclusive, ordenado por fecha."""
        bars = self.price_history.get(symbol, [])
        return sorted((b for b in bars if b.date <= self.as_of), key=lambda b: b.date)

    def last_cash_movement(self, currency: Currency) -> date | None:
        dates = [a.date for a in self.activities if a.currency == currency and a.date <= self.as_of]
        return max(dates) if dates else None

    def replay(self, day: date) -> Snapshot:
        """La cuenta "como si hoy fuera `day`": recorta historia y reprecia posiciones.

        Sirve para el modo demo (reproducir una caída real del pasado). Cantidades y
        saldos quedan como están hoy: es una aproximación declarada.
        """
        snap = self.model_copy(deep=True)
        snap.as_of = day
        snap.activities = [a for a in snap.activities if a.date <= day]
        for p in snap.positions:
            bars = snap.history(p.symbol)
            if bars:
                p.last_price = bars[-1].close
        return snap


def business_days_between(start: date, end: date) -> int:
    """Días hábiles (lunes a viernes) entre `start` (excluido) y `end` (incluido).

    TODO: sumar feriados de Argentina.
    """
    days, d = 0, start
    while d < end:
        d += timedelta(days=1)
        if d.weekday() < 5:
            days += 1
    return days
