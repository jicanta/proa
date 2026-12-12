"""Muestra el mensaje de perfil ("ya te conozco") sobre la cuenta real del simulador. Solo lectura."""

import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from app.iol_client import fetch_snapshot  # noqa: E402
from app.iol_rest import IOLRest  # noqa: E402
from app.profile import Onboarding, build_profile  # noqa: E402
from app.writer import render_profile  # noqa: E402

snap = fetch_snapshot(IOLRest())
onboarding = Onboarding(horizonte="medio", ante_caida_20="compro_mas", conocimiento=1, efectivo="money_market")
print(render_profile(build_profile(snap, onboarding)))
