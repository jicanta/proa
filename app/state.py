"""Estado local del agente (un solo usuario: la cuenta del equipo). JSON en disco, sin infra."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from app.events import Event
from app.profile import Profile

STATE_PATH = Path(os.environ.get("STATE_PATH", "state.json"))


class State(BaseModel):
    chat_id: int | None = None
    locked: bool = False  # chat fijado (demo): otro /start no se queda con el chat
    answers: dict[str, str] = Field(default_factory=dict)  # respuestas del onboarding
    profile: Profile = Field(default_factory=Profile)
    persona: str | None = None  # persona demo activa (None = cuenta real)
    events: dict[str, Event] = Field(default_factory=dict)  # por id de evento
    snoozed: dict[str, str] = Field(default_factory=dict)  # key de evento → fecha ISO hasta la que calla
    concepts_seen: list[str] = Field(default_factory=list)
    reserved_ars: float = 0.0  # efectivo reservado tras tomar ganancia
    floors: dict[str, float] = Field(default_factory=dict)  # pisos de precio que pidió vigilar (símbolo → precio)
    invested_ars: float = 0.0  # plata que puso a rendir a partir de avisos de Proa
    pending: dict[str, dict[str, Any]] = Field(default_factory=dict)  # operaciones esperando confirmación
    chat: list[dict[str, str]] = Field(default_factory=list)  # historial corto de "Explicame más"
    log: list[dict[str, Any]] = Field(default_factory=list)  # auditoría: qué se mandó y por qué

    def audit(self, what: str, **data: Any) -> None:
        self.log.append({"at": datetime.now().isoformat(timespec="seconds"), "what": what, **data})
        self.log = self.log[-200:]

    def save(self) -> None:
        tmp = STATE_PATH.with_suffix(".tmp")
        tmp.write_text(self.model_dump_json(indent=1))
        tmp.replace(STATE_PATH)


def load() -> State:
    if STATE_PATH.exists():
        try:
            return State.model_validate(json.loads(STATE_PATH.read_text()))
        except (ValueError, OSError):
            pass
    return State()
