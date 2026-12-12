"""Cliente mínimo de la Bot API de Telegram (long polling).

El token va en la URL: nunca se loguea una excepción de httpx tal cual, solo su tipo.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

logging.getLogger("httpx").setLevel(logging.WARNING)  # las URLs llevan el token

Buttons = list[list[tuple[str, str]]]  # filas de (texto, callback_data)


class TelegramError(RuntimeError):
    pass


class Telegram:
    def __init__(self, token: str) -> None:
        self._base = f"https://api.telegram.org/bot{token}"
        self._http = httpx.Client(timeout=40)

    def _call(self, method: str, **params: Any) -> Any:
        try:
            r = self._http.post(f"{self._base}/{method}", json=params)
            data = r.json()
        except (httpx.HTTPError, ValueError) as e:
            raise TelegramError(f"{method}: {type(e).__name__}") from None
        if not data.get("ok"):
            raise TelegramError(f"{method}: {data.get('description', 'error')}")
        return data["result"]

    def me(self) -> dict[str, Any]:
        return self._call("getMe")

    def send(self, chat_id: int, text: str, buttons: Buttons | None = None) -> int:
        params: dict[str, Any] = {"chat_id": chat_id, "text": text}
        if buttons:
            params["reply_markup"] = {"inline_keyboard": [
                [{"text": label, "callback_data": data} for label, data in row] for row in buttons]}
        return self._call("sendMessage", **params)["message_id"]

    def answer(self, callback_id: str, text: str = "") -> None:
        try:
            self._call("answerCallbackQuery", callback_query_id=callback_id, text=text)
        except TelegramError:
            pass  # el toque ya venció: no es grave

    def typing(self, chat_id: int) -> None:
        try:
            self._call("sendChatAction", chat_id=chat_id, action="typing")
        except TelegramError:
            pass

    def updates(self, offset: int, timeout: int = 25) -> list[dict[str, Any]]:
        return self._call("getUpdates", offset=offset, timeout=timeout,
                          allowed_updates=["message", "callback_query"])
