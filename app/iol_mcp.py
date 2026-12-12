"""Cliente del servidor MCP de IOL (https://mcp.invertironline.com).

Autorización: OAuth con registro dinámico de cliente y PKCE, resuelto por el SDK de MCP.
- Primera vez: `uv run python scripts/mcp_login.py` abre el navegador y guarda los tokens.
- Después: el SDK renueva el token solo con el refresh token.
Los tokens se guardan en MCP_AUTH_PATH (ignorado por git). En el deploy se siembran desde la
variable IOL_MCP_AUTH_JSON. Nunca se loguean.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client
from mcp.shared.auth import AuthorizationCodeResult, OAuthClientInformationFull, OAuthClientMetadata, OAuthToken

log = logging.getLogger("proa.mcp")
URL = os.environ.get("IOL_MCP_URL", "https://mcp.invertironline.com")
AUTH_PATH = Path(os.environ.get("MCP_AUTH_PATH", ".mcp-auth/iol.json"))
CALLBACK_PORT = 8765
REDIRECT_URI = f"http://localhost:{CALLBACK_PORT}/callback"

# Tools de solo lectura que puede usar el chat (allowlist explícita).
MARKET_TOOLS = [
    "get_asset_quote", "get_asset_info", "get_price_history", "get_options_chain", "get_next_corporate_events",
    "get_caucion_rates", "get_caucion_rate", "get_fixed_income_analytics", "simulate_fixed_income_by_amount",
    "simulate_fixed_income_by_nominals", "get_yield_curves", "get_yield_curve", "get_yield_curve_history",
    "get_yield_curve_instruments", "simulate_yield_curve", "get_fci_funds",
]
ACCOUNT_TOOLS = ["get_portfolio", "get_balance", "get_activities", "get_order_status", "get_stop_loss_and_take_profit"]


class NotAuthorized(RuntimeError):
    pass


class McpError(RuntimeError):
    """Una tool del MCP devolvió error, o la conexión falló."""


def _unwrap(e: BaseException) -> BaseException:
    """El SDK corre sobre grupos de tareas: el error real viene envuelto en un ExceptionGroup."""
    while isinstance(e, BaseExceptionGroup) and e.exceptions:
        e = e.exceptions[0]
    return e


class FileStorage(TokenStorage):
    """Tokens y datos del cliente OAuth en un JSON local."""

    def _read(self) -> dict[str, Any]:
        """Lo más nuevo entre el archivo local y la semilla del entorno (deploy)."""
        stored = json.loads(AUTH_PATH.read_text()) if AUTH_PATH.exists() else {}
        seed_raw = os.environ.get("IOL_MCP_AUTH_JSON")
        seed = json.loads(seed_raw) if seed_raw else {}
        return seed if seed.get("saved_at", 0) > stored.get("saved_at", 0) else stored

    def _write(self, key: str, value: dict[str, Any]) -> None:
        data = self._read()
        data[key] = value
        if key == "tokens":
            data["saved_at"] = time.time()  # el token trae una duración relativa: guardamos desde cuándo
        AUTH_PATH.parent.mkdir(parents=True, exist_ok=True)
        AUTH_PATH.write_text(json.dumps(data))
        AUTH_PATH.chmod(0o600)

    async def get_tokens(self) -> OAuthToken | None:
        raw = self._read().get("tokens")
        return OAuthToken.model_validate(raw) if raw else None

    async def set_tokens(self, tokens: OAuthToken) -> None:
        self._write("tokens", tokens.model_dump(mode="json"))

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        raw = self._read().get("client")
        return OAuthClientInformationFull.model_validate(raw) if raw else None

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        self._write("client", client_info.model_dump(mode="json"))


def authorized() -> bool:
    return bool(FileStorage()._read().get("tokens"))


def _provider(interactive: bool) -> OAuthClientProvider:
    async def open_browser(url: str) -> None:
        if not interactive:
            raise NotAuthorized("El MCP de IOL no está autorizado. Correr: uv run python scripts/mcp_login.py")
        print(f"\nAbrí este link para autorizar a Proa en IOL (si no se abrió solo):\n{url}\n")
        webbrowser.open(url)

    async def wait_callback() -> AuthorizationCodeResult:
        if not interactive:
            raise NotAuthorized("El MCP de IOL no está autorizado.")
        result: dict[str, str | None] = {}

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                query = parse_qs(urlparse(self.path).query)
                if "code" in query:
                    result.update(code=query["code"][0], state=query.get("state", [None])[0],
                                  iss=query.get("iss", [None])[0])
                body = "Listo: Proa quedó autorizado. Ya podés cerrar esta pestaña." if "code" in query else "Falta el código."
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(f"<h2>{body}</h2>".encode())

            def log_message(self, *args: Any) -> None:  # el código de autorización no va al log
                pass

        server = HTTPServer(("127.0.0.1", CALLBACK_PORT), Handler)
        server.timeout = 300
        while "code" not in result:
            await asyncio.to_thread(server.handle_request)
        server.server_close()
        return AuthorizationCodeResult(code=result["code"] or "", state=result.get("state"), iss=result.get("iss"))

    metadata = OAuthClientMetadata.model_validate({
        "client_name": "Proa (HackaIOL)",
        "redirect_uris": [REDIRECT_URI],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    })
    return OAuthClientProvider(server_url=URL, client_metadata=metadata, storage=FileStorage(),
                               redirect_handler=open_browser, callback_handler=wait_callback)


async def _with_session(fn: Any, interactive: bool = False) -> Any:
    provider = _provider(interactive)
    # El SDK carga el token guardado sin saber cuándo vence, y con un token vencido intenta un
    # login nuevo por navegador. Le decimos el vencimiento real para que use el refresh token.
    await provider._initialize()
    tokens = provider.context.current_tokens
    if tokens:
        saved_at = FileStorage()._read().get("saved_at", 0)
        provider.context.token_expiry_time = saved_at + (tokens.expires_in or 900) - 60
    async with create_mcp_http_client(auth=provider) as http:
        async with streamable_http_client(URL, http_client=http) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await fn(session)


def _run(coro: Any) -> Any:
    """Corre una corrutina desde código síncrono, aunque ya haya un loop en este hilo."""
    def run() -> Any:
        try:
            return asyncio.run(coro)
        except BaseException as e:
            inner = _unwrap(e)
            if isinstance(inner, (NotAuthorized, McpError)):
                raise inner from None
            raise McpError(f"{type(inner).__name__}: {str(inner)[:200]}") from None

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return run()
    box: dict[str, Any] = {}

    def worker() -> None:
        try:
            box["value"] = run()
        except BaseException as e:  # se relanza en el hilo que llamó
            box["error"] = e

    t = threading.Thread(target=worker)
    t.start()
    t.join()
    if "error" in box:
        raise box["error"]
    return box["value"]


def list_tools(interactive: bool = False) -> list[dict[str, Any]]:
    async def fn(session: ClientSession) -> list[dict[str, Any]]:
        result = await session.list_tools()
        return [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema
                 if hasattr(t, "input_schema") else getattr(t, "inputSchema", {})} for t in result.tools]
    return _run(_with_session(fn, interactive))


def call_tool(name: str, arguments: dict[str, Any] | None = None) -> str:
    """Llama una tool del MCP y devuelve su resultado como texto."""
    from app import trace
    t0 = time.time()
    try:
        return _call_tool(name, arguments)
    finally:
        trace.add("mcp", name, "tool del MCP de IOL", (time.time() - t0) * 1000)


def _call_tool(name: str, arguments: dict[str, Any] | None = None) -> str:
    async def fn(session: ClientSession) -> str:
        result = await session.call_tool(name, arguments or {})
        parts = [getattr(block, "text", "") for block in getattr(result, "content", [])]
        text = "\n".join(p for p in parts if p)
        if getattr(result, "is_error", False) or getattr(result, "isError", False):
            raise McpError(f"{name}: {text[:300]}")
        return text
    return _run(_with_session(fn))


def access_token() -> str | None:
    """Token vigente para el conector MCP de la API de Anthropic. Renueva si hace falta."""
    if not authorized():
        return None
    try:
        list_tools()  # abrir una sesión fuerza la renovación si el token venció
    except Exception as e:  # sin MCP, el chat sigue funcionando con el contexto de la cuenta
        log.warning("MCP de IOL no disponible (%s)", type(e).__name__)
        return None
    return (FileStorage()._read().get("tokens") or {}).get("access_token")
