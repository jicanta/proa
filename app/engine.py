"""Motor: corre los watchers, filtra lo silenciado y ordena por urgencia × impacto en $."""

from __future__ import annotations

from app.events import Event
from app.profile import Profile
from app.snapshot import Snapshot
from app.state import State
from app.watchers import ALL


def daily_budget(profile: Profile) -> int:
    """Cuántos avisos por día según el perfil (AGENTS.md §2.8). Base: 3."""
    if profile.rotacion >= 65:
        return 5
    if profile.riesgo < 35 and profile.liquidez >= 60:
        return 2
    return 3


def detect(snap: Snapshot, state: State) -> list[Event]:
    events: list[Event] = []
    for check in ALL:
        events.extend(check(snap, state.profile, state.reserved_ars))
    today = snap.as_of.isoformat()
    events = [e for e in events if state.snoozed.get(e.key, "") < today]
    events.sort(key=lambda e: e.sort_key(), reverse=True)
    return events[: daily_budget(state.profile)]
