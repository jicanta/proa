"""Autoriza a Proa en el servidor MCP de IOL (una sola vez). Abre el navegador.

Uso:  uv run python scripts/mcp_login.py
Guarda los tokens en .mcp-auth/ (ignorado por git) y lista las tools disponibles. No muestra tokens.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import iol_mcp  # noqa: E402

tools = iol_mcp.list_tools(interactive=True)
Path("fixtures/raw").mkdir(parents=True, exist_ok=True)
Path("fixtures/raw/mcp_tools.json").write_text(json.dumps(tools, indent=1, ensure_ascii=False))
print(f"\n✅ Proa quedó autorizado en el MCP de IOL. Tools disponibles: {len(tools)}")
print(", ".join(t["name"] for t in tools))
