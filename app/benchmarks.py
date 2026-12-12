"""Tasas de referencia: cuánto rinden hoy los fondos de dinero de billeteras y otros brokers.

Fuente: valor de cuotaparte diario informado a CAFCI, vía la API pública de ArgentinaDatos
(https://api.argentinadatos.com). La tasa es el rendimiento del último día hábil, anualizado (TNA).
Es un dato de contexto: si la fuente falla, el aviso sale igual sin la comparación.
"""

from __future__ import annotations

import logging
import os
import time
from datetime import date

import httpx

from app.snapshot import RateQuote

log = logging.getLogger("proa.benchmarks")
API = "https://api.argentinadatos.com/v1/finanzas/fci/mercadoDinero"
# Entidad que ve el usuario → fondo de dinero que usa (clase minorista).
FUNDS = {
    "Mercado Pago": "Mercado Fondo - Clase A",
    "Ualá": "Ualintec Ahorro Pesos - Clase A",
    "Balanz": "Balanz Capital Money Market - Clase A",
    "Cocos": "Cocos Ahorro - Clase A",
}
TTL = 6 * 3600
_cache: tuple[float, list[RateQuote]] = (0.0, [])


def compute(last: list[dict], previous: list[dict]) -> list[RateQuote]:
    """TNA de cada fondo a partir de sus dos últimos valores de cuotaparte."""
    a = {f["fondo"]: f for f in last}
    b = {f["fondo"]: f for f in previous}
    out: list[RateQuote] = []
    for entity, fund in FUNDS.items():
        new, old = a.get(fund), b.get(fund)
        if not new or not old or not new.get("vcp") or not old.get("vcp"):
            continue
        days = (date.fromisoformat(new["fecha"]) - date.fromisoformat(old["fecha"])).days
        if not 1 <= days <= 5:
            continue
        tna = (new["vcp"] / old["vcp"] - 1) * 365 / days
        if 0 < tna < 2:  # descarta datos rotos
            out.append(RateQuote(id=f"ref:{entity}", label=entity, tna=round(tna, 4)))
    return sorted(out, key=lambda r: -r.tna)


def fetch() -> list[RateQuote]:
    """Tasas de referencia del día, con caché. Nunca lanza: ante un error devuelve lo último que tenía."""
    global _cache
    if os.environ.get("PROA_BENCHMARKS", "on") == "off":
        return []
    if time.time() - _cache[0] < TTL:
        return _cache[1]
    try:
        with httpx.Client(timeout=6, headers={"User-Agent": "generic-client"}) as http:
            last = http.get(f"{API}/ultimo").json()
            previous = http.get(f"{API}/penultimo").json()
        _cache = (time.time(), compute(last, previous))
        from app import trace
        trace.add("externo", "CAFCI · rendimiento de fondos de dinero", f"{len(_cache[1])} entidades (vía ArgentinaDatos)")
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as e:
        log.warning("Sin tasas de referencia (%s)", type(e).__name__)
        _cache = (time.time() - TTL + 300, _cache[1])  # reintenta en 5 minutos
    return _cache[1]
