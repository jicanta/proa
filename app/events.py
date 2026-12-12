"""Eventos: lo que detecta un watcher. El redactor los convierte en mensajes."""

from __future__ import annotations

import hashlib
from enum import IntEnum
from typing import Any

from pydantic import BaseModel, Field


class Urgency(IntEnum):
    BAJA = 0  # puede esperar horas (plata parada, concentración)
    MEDIA = 1
    ALTA = 2  # pasa ahora (caída en curso, suba que se puede dar vuelta)


class Action(BaseModel):
    id: str  # "explicar", "simular", "hacer", "ahora_no", "mantener", ...
    label: str


EXPLICAR = Action(id="explicar", label="Explicame más")
AHORA_NO = Action(id="ahora_no", label="Ahora no")


class Event(BaseModel):
    kind: str  # "plata_parada", "antipanico", "anti_euforia", "perfil"
    key: str  # identifica el "mismo" evento para dedupe (ej. "plata_parada:ARS")
    urgency: Urgency = Urgency.BAJA
    impact_ars: float = 0.0
    facts: dict[str, Any] = Field(default_factory=dict)  # números verificados, los arma el código
    concept: str | None = None  # concepto que enseña (glosario)
    actions: list[Action] = Field(default_factory=list)

    @property
    def id(self) -> str:
        """Id corto (entra en el callback_data de 64 bytes de Telegram)."""
        return hashlib.sha1(self.key.encode()).hexdigest()[:8]

    def sort_key(self) -> tuple[int, float]:
        return (int(self.urgency), self.impact_ars)
