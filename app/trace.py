"""Traza en vivo: qué está haciendo Proa por dentro (llamadas a IOL, al MCP, a Claude, reglas, mensajes).

Es un registro en memoria para el panel. No guarda secretos: solo rutas, nombres de tools y resúmenes.
"""

from __future__ import annotations

import itertools
from collections import Counter, deque
from datetime import datetime, timedelta, timezone

ART = timezone(timedelta(hours=-3))
EVENTS: deque[dict] = deque(maxlen=400)
TOTALS: Counter = Counter()
_seq = itertools.count(1)


def add(kind: str, title: str, detail: object = "", ms: float | None = None) -> None:
    """kind: api · mcp · claude · regla · telegram · usuario · orden · externo"""
    TOTALS[kind] += 1
    EVENTS.append({"id": next(_seq), "t": datetime.now(ART).strftime("%H:%M:%S"), "kind": kind,
                   "title": title, "detail": str(detail)[:170], "ms": round(ms) if ms is not None else None})


def since(last_id: int) -> list[dict]:
    return [e for e in EVENTS if e["id"] > last_id]
