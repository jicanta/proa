"""Perfil del usuario: 5 dimensiones calculadas en código + un arquetipo visible.

Spec en AGENTS.md §2.4. Lo que hace pesa más que lo que dice (70/30).
"""

from __future__ import annotations

from datetime import timedelta
from typing import Literal

from pydantic import BaseModel, Field

from app.market import find_drop_episodes, price_on
from app.snapshot import RENTA_VARIABLE, ActivityKind, Snapshot

BEHAVIOR_WEIGHT = 0.7
EMA_ALPHA = 0.2  # cuánto mueve cada señal nueva
MANUAL_ALPHA = 0.6  # una corrección del usuario pesa más

Dimension = Literal["riesgo", "temperamento", "conocimiento", "liquidez", "rotacion"]


class Onboarding(BaseModel):
    horizonte: Literal["corto", "medio", "largo"]
    ante_caida_20: Literal["vendo", "espero", "compro_mas"]
    conocimiento: int = Field(ge=0, le=3)
    efectivo: Literal["parado", "money_market"]


class Profile(BaseModel):
    riesgo: float = 50  # 0-100
    temperamento: float = 50  # 0 nervioso - 100 holder
    conocimiento: float = 1  # 0-3
    liquidez: float = 50  # 0-100: preferencia por tener efectivo
    rotacion: float = 40  # 0-100: cuánto opera / rota
    evidence: list[str] = Field(default_factory=list)  # frases para "ya te conozco"

    @property
    def archetype(self) -> str:
        if self.riesgo < 35 and self.liquidez >= 60:
            return "🐢 Ahorrista cauto"
        if self.rotacion >= 65 and self.temperamento < 45:
            return "⚡ Trader inquieto"
        if self.temperamento >= 65 and self.rotacion < 40:
            return "💎 Holder de acero"
        if self.conocimiento >= 2:
            return "🎯 Estratega"
        return "🧭 Explorador"

    def update(self, dim: Dimension, signal: float, manual: bool = False) -> None:
        """Media móvil exponencial: cada señal mueve un poco la dimensión."""
        alpha = MANUAL_ALPHA if manual else EMA_ALPHA
        current = getattr(self, dim)
        setattr(self, dim, current + alpha * (signal - current))


def from_onboarding(o: Onboarding) -> Profile:
    horizonte = {"corto": 25, "medio": 50, "largo": 75}[o.horizonte]
    caida = {"vendo": 20, "espero": 55, "compro_mas": 85}[o.ante_caida_20]
    return Profile(
        riesgo=(horizonte + caida) / 2,
        temperamento={"vendo": 20, "espero": 60, "compro_mas": 85}[o.ante_caida_20],
        conocimiento=o.conocimiento,
        liquidez={"parado": 70, "money_market": 40}[o.efectivo],
        rotacion=40,
    )


def _clamp(x: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, x))


def from_history(snap: Snapshot) -> tuple[dict[str, float], list[str]]:
    """Dimensiones que se pueden inferir del historial y la cartera, con su evidencia."""
    dims: dict[str, float] = {}
    evidence: list[str] = []
    total = snap.total_value_ars()

    # riesgo: peso de renta variable en la cartera
    if total > 0 and snap.positions:
        rv = sum(snap.to_ars(p.value, p.currency) for p in snap.positions if p.asset_type in RENTA_VARIABLE)
        dims["riesgo"] = _clamp(rv / total * 100)

    # liquidez: qué parte de la cuenta está en efectivo
    if total > 0:
        cash = sum(snap.to_ars(c.available, c.currency) for c in snap.cash)
        dims["liquidez"] = _clamp(cash / total * 200)

    trades = [a for a in snap.activities if a.kind in (ActivityKind.COMPRA, ActivityKind.VENTA)]

    # rotacion: operaciones por mes en los últimos 6 meses (8/mes o más = 100)
    recent = [a for a in trades if a.date >= snap.as_of - timedelta(days=180)]
    if trades:
        dims["rotacion"] = _clamp(len(recent) / 6 / 8 * 100)

    # conocimiento: variedad de instrumentos usados
    kinds = {p.asset_type for p in snap.positions}
    if kinds:
        dims["conocimiento"] = min(3.0, 0.5 + 0.75 * (len(kinds) - 1))

    # temperamento: ¿vendió en las caídas fuertes de lo que tenía?
    held, panic = 0, 0
    for symbol in {a.symbol for a in trades if a.symbol}:
        bars = snap.history(symbol)
        buys = [a for a in trades if a.symbol == symbol and a.kind == ActivityKind.COMPRA]
        if not bars or not buys:
            continue
        first_buy = min(a.date for a in buys)
        for ep in find_drop_episodes(bars, min_drop=-0.08):
            if ep.start < first_buy:
                continue
            sold = any(
                a.symbol == symbol and a.kind == ActivityKind.VENTA
                and ep.start <= a.date <= ep.bottom + timedelta(days=10)
                for a in trades
            )
            label = f"{ep.start.strftime('%d/%m/%Y')}"
            if sold:
                panic += 1
                evidence.append(f"En la caída de {symbol} de {label} ({ep.drop:.0%}) vendiste.")
            else:
                held += 1
                now = price_on(bars, snap.as_of)
                since = f" Desde ahí, {symbol} hizo {now / ep.pre_price - 1:+.0%}." if now else ""
                evidence.append(f"En la caída de {symbol} de {label} ({ep.drop:.0%}) no vendiste.{since}")
    if held + panic:
        dims["temperamento"] = held / (held + panic) * 100

    return dims, evidence


def build_profile(snap: Snapshot, onboarding: Onboarding | None) -> Profile:
    """Perfil inicial: historial (70%) + onboarding (30%). Sin historial, manda el onboarding."""
    base = from_onboarding(onboarding) if onboarding else Profile()
    dims, evidence = from_history(snap)
    profile = base.model_copy()
    for dim, value in dims.items():
        prior = getattr(base, dim)
        setattr(profile, dim, BEHAVIOR_WEIGHT * value + (1 - BEHAVIOR_WEIGHT) * prior)
    profile.evidence = evidence
    # Lo que dice contradice lo que hace: lo registramos para decirlo con tacto.
    if onboarding and "temperamento" in dims and abs(dims["temperamento"] - base.temperamento) >= 40:
        if dims["temperamento"] < base.temperamento:
            profile.evidence.append("Dijiste que bancabas las caídas, pero tu historial dice que vendés. Te voy a cuidar un poco más.")
        else:
            profile.evidence.append("Dijiste que las caídas te ponen nervioso, pero tu historial dice que aguantás. Bien ahí.")
    return profile
