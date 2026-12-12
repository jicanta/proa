"""Cliente mínimo de la API REST de IOL (contra el simulador durante la hackathon).

Auth: password grant. El access token dura 15 min y el refresh, 30 días.
Ver docs/tech/iol-mcp-y-api.md. Nunca loguear tokens ni credenciales.
"""

from __future__ import annotations

import os
import time
from typing import Any

import httpx

from app import trace

API = os.environ.get("IOL_API_URL", "https://api.iolinversiones.com")


class IOLError(RuntimeError):
    pass


class IOLRest:
    def __init__(self, username: str | None = None, password: str | None = None) -> None:
        self._username = username or os.environ["IOL_USERNAME"]
        self._password = password or os.environ["IOL_PASSWORD"]
        self._tok: dict[str, Any] | None = None
        self._exp = 0.0
        self._http = httpx.Client(base_url=API, timeout=20)

    def _auth(self, body: dict[str, str]) -> None:
        t0 = time.time()
        r = self._http.post("/auth/token", json=body)
        trace.add("api", "POST /auth/token", f"sesión · HTTP {r.status_code}", (time.time() - t0) * 1000)
        if r.status_code >= 400:
            # Sin el body: puede tener detalles de la cuenta. Solo el status.
            raise IOLError(f"auth falló: HTTP {r.status_code}")
        data = r.json()["data"]
        self._tok = data
        self._exp = time.time() + int(data.get("expires_in", 900)) - 60

    def token(self) -> str:
        if self._tok is None:
            self._auth({"grant_type": "password", "username": self._username, "password": self._password})
        elif time.time() > self._exp:
            try:
                self._auth({"grant_type": "refresh_token", "refresh_token": self._tok["refresh_token"]})
            except IOLError:
                self._tok = None
                return self.token()
        assert self._tok is not None
        return self._tok["access_token"]

    def get(self, path: str, **params: Any) -> Any:
        token, t0 = self.token(), time.time()
        r = self._http.get(path, params=params, headers={"Authorization": f"Bearer {token}"})
        trace.add("api", f"GET {path}", f"HTTP {r.status_code}", (time.time() - t0) * 1000)
        if r.status_code >= 400:
            raise IOLError(f"GET {path}: HTTP {r.status_code} {r.text[:300]}")
        return r.json().get("data")

    def post(self, path: str, body: dict[str, Any], idempotency_key: str | None = None) -> Any:
        headers = {"Authorization": f"Bearer {self.token()}"}
        if idempotency_key:
            headers["X-Idempotency-Key"] = idempotency_key
        t0 = time.time()
        r = self._http.post(path, json=body, headers=headers)
        trace.add("api", f"POST {path}", f"HTTP {r.status_code}", (time.time() - t0) * 1000)
        if r.status_code >= 400:
            raise IOLError(f"POST {path}: HTTP {r.status_code} {r.text[:300]}")
        return r.json().get("data")
