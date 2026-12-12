"""Muestra el mensaje de plata parada sobre la cuenta real: plantilla y versión de Claude.

Uso:  uv run python scripts/try_writer.py
"""

import logging
import sys
import time
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()
logging.basicConfig(level=logging.INFO)

from app.engine import detect  # noqa: E402
from app.iol_client import fetch_snapshot  # noqa: E402
from app.iol_rest import IOLRest  # noqa: E402
from app.profile import Profile  # noqa: E402
from app.state import State  # noqa: E402
from app.universe import allowed_symbols  # noqa: E402
from app.writer import polish, render  # noqa: E402

snap = fetch_snapshot(IOLRest())
snap.as_of += timedelta(days=5)
for profile in (Profile(conocimiento=0.5, temperamento=25), Profile(conocimiento=2.8, temperamento=85)):
    state = State(profile=profile)
    event = detect(snap, state)[0]
    template = render(event, profile, seen=[])
    t0 = time.time()
    text = polish(template, profile, allowed_symbols(snap))
    print(f"\n===== {profile.archetype} · conocimiento {profile.conocimiento} · {time.time() - t0:.1f}s"
          f" · {'CLAUDE' if text != template else 'PLANTILLA'} =====\n{text}")
print("\n===== PLANTILLA ORIGINAL =====\n" + template)
