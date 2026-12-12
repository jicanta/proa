"""Momentos de calendario: fechas que le dan a Proa un motivo real para escribir (AGENTS.md §2.8).

Dos tipos:
- Fijos, por regla: aguinaldo, cierre de trimestre, elecciones.
- De la cartera, con datos externos: resultados trimestrales de las empresas (fecha estimada que
  publica Nasdaq) y cobros de dividendos o bonos (tool `get_next_corporate_events` del MCP de IOL).

Los datos externos nunca frenan nada: si una fuente falla, ese tipo de aviso no sale.
"""

from __future__ import annotations

import json
import logging
import re
import time
from datetime import date, datetime, timedelta

import httpx

from app.snapshot import CASH_LIKE, AssetType, CalendarItem, Position

log = logging.getLogger("proa.calendar")

# Cuántos días antes de la fecha empieza a valer el aviso.
LEAD_DAYS = {"aguinaldo": 7, "trimestre": 3, "elecciones": 14, "resultados": 5, "cobro": 5}
TTL = 12 * 3600
_cache: dict[str, tuple[float, list[CalendarItem]]] = {}


# --- Fijos ---------------------------------------------------------------------------

def _fourth_sunday_of_october(year: int) -> date:
    d = date(year, 10, 1)
    first_sunday = d + timedelta(days=(6 - d.weekday()) % 7)
    return first_sunday + timedelta(days=21)


def fixed_items(start: date, days: int = 400) -> list[CalendarItem]:
    """Aguinaldo (30/6 y 18/12), cierres de trimestre y elecciones nacionales (4.º domingo de octubre, años impares)."""
    end = start + timedelta(days=days)
    items: list[CalendarItem] = []
    for year in range(start.year, end.year + 1):
        items.append(CalendarItem(day=date(year, 6, 30), kind="aguinaldo", detail="primera"))
        items.append(CalendarItem(day=date(year, 12, 18), kind="aguinaldo", detail="segunda"))
        for month, last in ((3, 31), (6, 30), (9, 30), (12, 31)):
            items.append(CalendarItem(day=date(year, month, last), kind="trimestre"))
        if year % 2 == 1:
            items.append(CalendarItem(day=_fourth_sunday_of_october(year), kind="elecciones",
                                      detail="generales" if year % 4 == 3 else "legislativas"))
    return sorted((i for i in items if start <= i.day <= end), key=lambda i: i.day)


# --- De la cartera -------------------------------------------------------------------

EARNINGS_DATE = re.compile(r"report earnings on\s+(\d{2})/(\d{2})/(\d{4})")


def parse_earnings(report_text: str) -> date | None:
    """Fecha estimada de resultados en el texto de Nasdaq ("... report earnings on 02/03/2027")."""
    m = EARNINGS_DATE.search(report_text or "")
    return date(int(m.group(3)), int(m.group(1)), int(m.group(2))) if m else None


def _earnings(symbol: str) -> list[CalendarItem]:
    r = httpx.get(f"https://api.nasdaq.com/api/analyst/{symbol}/earnings-date", timeout=8,
                  headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    day = parse_earnings((r.json().get("data") or {}).get("reportText", ""))
    from app import trace
    trace.add("externo", f"Nasdaq · fecha de resultados de {symbol}", day.isoformat() if day else "sin fecha")
    return [CalendarItem(day=day, kind="resultados", symbol=symbol, detail="fecha estimada")] if day else []


def parse_corporate_events(symbol: str, raw: str) -> list[CalendarItem]:
    """Fechas de pago y ex-dividendo de la respuesta de `get_next_corporate_events`.

    No conocemos el formato exacto de antemano: se toman los campos cuyo nombre habla de pago o
    de ex-dividendo y cuyo valor empieza con una fecha ISO.
    """
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    items: list[CalendarItem] = []

    def walk(node: object, path: str = "") -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, f"{path}.{key}".lower())
        elif isinstance(node, list):
            for value in node:
                walk(value, path)
        elif isinstance(node, str) and re.match(r"\d{4}-\d{2}-\d{2}", node):
            kind = "ex-dividendo" if "ex" in path.split(".")[-1] or "ex_" in path else "pago" if "pay" in path or "pago" in path else None
            if kind:
                try:
                    items.append(CalendarItem(day=datetime.fromisoformat(node[:10]).date(), kind="cobro",
                                              symbol=symbol, detail=kind))
                except ValueError:
                    pass

    walk(data)
    return items


def _payments(symbol: str) -> list[CalendarItem]:
    from app import iol_mcp  # import tardío: el MCP es opcional
    if not iol_mcp.authorized():
        return []
    raw = iol_mcp.call_tool("get_next_corporate_events", {"ticker": symbol})
    items = parse_corporate_events(symbol, raw)
    if not items and raw:
        log.info("get_next_corporate_events(%s) sin fechas reconocibles: %s", symbol, raw[:200])
    return items


def portfolio_items(positions: list[Position]) -> list[CalendarItem]:
    """Resultados y cobros de lo que el usuario tiene. Con caché; nunca lanza."""
    out: list[CalendarItem] = []
    for p in positions:
        if p.asset_type in CASH_LIKE:
            continue
        sources = [("cobro", _payments)]
        if p.asset_type == AssetType.CEDEAR and not p.is_diversified:
            sources.append(("resultados", _earnings))
        for name, fetch in sources:
            key = f"{name}:{p.symbol}"
            cached = _cache.get(key)
            if cached and time.time() - cached[0] < TTL:
                out.extend(cached[1])
                continue
            try:
                items = fetch(p.symbol)
                _cache[key] = (time.time(), items)
            except Exception as e:  # noqa: BLE001  (fuente externa: no puede frenar el snapshot)
                log.warning("Calendario %s: %s", key, type(e).__name__)
                items = cached[1] if cached else []
                _cache[key] = (time.time() - TTL + 600, items)  # reintenta en 10 minutos
            out.extend(items)
    return out


# --- Para el watcher y el panel ---------------------------------------------------------

def item_key(item: CalendarItem) -> str:
    return f"{item.kind}:{item.symbol or ''}:{item.day.isoformat()}"


def upcoming(today: date, portfolio: list[CalendarItem], days: int = 400) -> list[CalendarItem]:
    """Todo lo que viene, ordenado por fecha (fijos + cartera)."""
    items = fixed_items(today, days) + [i for i in portfolio if today <= i.day <= today + timedelta(days=days)]
    return sorted(items, key=lambda i: (i.day, i.kind))
