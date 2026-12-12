"""Operaciones contra el SIMULADOR de IOL: siempre estimar primero, ejecutar solo con confirmación.

Ejecutar requiere PROA_TRADING=simulador en el entorno. Nunca se usa la web de IOL (es plata real).
"""

from __future__ import annotations

import os
import uuid
from datetime import date
from typing import Any

from app.iol_rest import IOLError, IOLRest


def trading_enabled() -> bool:
    return os.environ.get("PROA_TRADING", "") == "simulador"


def _require_trading() -> None:
    if not trading_enabled():
        raise IOLError("Ejecución deshabilitada: falta PROA_TRADING=simulador")


# --- Caución ---------------------------------------------------------------------

def caucion_body(amount: float, term_id: int = 1) -> dict[str, Any]:
    return {"amount": round(amount, 2), "currency": "ARS", "price_type": "market", "term_id": term_id}


def estimate_caucion(iol: IOLRest, amount: float, term_id: int = 1) -> list[dict[str, Any]]:
    """Costos (comisión, derechos, IVA) de colocar una caución. No opera."""
    return iol.post("/broker/repos/estimate", caucion_body(amount, term_id)) or []


def place_caucion(iol: IOLRest, amount: float, term_id: int = 1) -> Any:
    _require_trading()
    return iol.post("/broker/repos", caucion_body(amount, term_id), idempotency_key=str(uuid.uuid4()))


def total_fees(fees: list[dict[str, Any]]) -> float:
    return sum(float(f.get("amount", 0)) + float(f.get("vat_amount", 0)) for f in fees)


# --- Órdenes ---------------------------------------------------------------------

def order_body(symbol: str, side: str, *, quantity: float | None = None, notional: float | None = None,
               market: str = "BCBA") -> dict[str, Any]:
    body: dict[str, Any] = {"symbol": symbol, "market_id": market, "side": side, "order_type": "market",
                            "due_date": date.today().isoformat(), "settlement_term": "T1"}
    if quantity is not None:
        body["quantity"] = quantity
    else:
        body["notional"] = round(notional or 0, 2)
    return body


def estimate_order(iol: IOLRest, symbol: str, side: str, **kw: Any) -> dict[str, Any]:
    """Costos de una orden. No opera.

    Ojo (verificado en el simulador): las compras se estiman por `notional` y las ventas por
    `quantity`. La otra combinación devuelve 422.
    """
    return iol.post("/broker/orders/estimate", order_body(symbol, side, **kw)) or {}


def place_order(iol: IOLRest, symbol: str, side: str, **kw: Any) -> Any:
    _require_trading()
    return iol.post("/broker/orders", order_body(symbol, side, **kw), idempotency_key=str(uuid.uuid4()))


def order_costs(estimate: dict[str, Any]) -> tuple[float, float]:
    """(monto de la operación, costos totales) de una estimación de orden."""
    fees = estimate.get("regulatory_fees", {})
    costs = (float(estimate.get("commission", {}).get("value", 0)) + float(fees.get("vat", {}).get("value", 0))
             + float(fees.get("market_fee", {}).get("value", 0)))
    return float(estimate.get("amount", {}).get("value", 0)), costs
