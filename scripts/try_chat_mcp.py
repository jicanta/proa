"""Prueba el chat de Proa con las tools del MCP de IOL en vivo.

Uso:  uv run python scripts/try_chat_mcp.py "tu pregunta"
"""

import logging
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()
logging.basicConfig(level=logging.WARNING)

from app import iol_mcp  # noqa: E402
from app.profile import Profile  # noqa: E402
from app.writer import chat  # noqa: E402

question = sys.argv[1] if len(sys.argv) > 1 else "¿Cuánto paga hoy una caución a 7 días y qué fondos de plazo fijo en pesos hay?"
token = iol_mcp.access_token()
print("MCP autorizado:", bool(token))
t0 = time.time()
answer = chat('{"efectivo_ars": 9033520, "posiciones": [{"activo": "GOOGL", "cantidad": 119}]}',
              Profile(conocimiento=1), [], question,
              mcp_token=token, mcp_tools=iol_mcp.MARKET_TOOLS + iol_mcp.ACCOUNT_TOOLS)
print(f"\n({time.time() - t0:.1f}s)\n{answer}")
