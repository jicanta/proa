"""Flujos del bot de punta a punta, con Telegram e IOL simulados en memoria."""

from datetime import date, timedelta

import pytest

from app.snapshot import CalendarItem

from app import personas
from app.bot import Bot
from tests.factories import TODAY, bars, flat

# Historia de GOOGL con dos caídas fuertes (20% y 12%) y un precio final 40% arriba.
CLOSES = (flat(500, 100) + [100 - 4 * k for k in range(1, 6)] + [80 + 2 * k for k in range(1, 16)]
          + flat(100, 110) + [110 - 2.6 * k for k in range(1, 6)] + [97 + 2 * k for k in range(1, 11)]
          + flat(100, 140))
BARS = [{"datetime": f"{b.date}T20:00:00.000Z", "close": b.close} for b in bars(CLOSES)]


class FakeTelegram:
    def __init__(self):
        self.sent = []

    def send(self, chat_id, text, buttons=None):
        self.sent.append((text, [d for row in (buttons or []) for _, d in row]))
        return len(self.sent)

    def answer(self, *a, **k): ...
    def typing(self, *a, **k): ...

    @property
    def last(self):
        return self.sent[-1]


class FakeIOL:
    def __init__(self):
        self.posts = []

    def get(self, path, **params):
        if path.endswith("/balances"):
            return {"ars": {"currency": "ARS", "available": {"t0": 9_000_000}},
                    "usd": {"currency": "USD", "available": {"t0": 10_000}}}
        if path.endswith("/positions"):
            return {"positions": [{
                "instrument": {"symbol": "GOOGL", "type": "CEDEARS", "exchange": "BCBA", "currency": "ARS", "country": "AR"},
                "availability": {"quantity_available": 119, "quantity_held": 0},
                "cost_basis": {"average_entry_price": 139.0}, "market_value": {"current_price": 140.0}}]}
        if path.endswith("/activities"):
            return [{"activity_type": "Deposit", "trade_date": f"{TODAY}T12:00:00", "currency": "ARS", "net_amount": 10_000_000}]
        if path.endswith("/operations"):
            return []
        if path.endswith("/repos/quotes"):
            return [{"bid": {"rate": 20}, "ask": {"rate": 20.1}}]
        if path.endswith("/bars"):
            return {"bars": BARS if "GOOGL" in path else []}
        if path.endswith("/quote"):
            return {"prices": {"current": 1000.0 if "AL30D" not in path else 1.0}}
        raise AssertionError(f"GET inesperado: {path}")

    def post(self, path, body, idempotency_key=None):
        self.posts.append((path, body))
        if path.endswith("/repos/estimate"):
            return [{"amount": 5.0, "vat_amount": 1.0}]
        if path.endswith("/orders/estimate"):
            amount = body.get("notional") or body["quantity"] * 140.0
            return {"amount": {"value": amount}, "commission": {"value": amount * 0.005}, "regulatory_fees": {}}
        return {"order_id": "1"}

    def placed(self):
        return [(p, b) for p, b in self.posts if not p.endswith("/estimate")]


@pytest.fixture
def bot(tmp_path, monkeypatch):
    monkeypatch.setattr("app.state.STATE_PATH", tmp_path / "state.json")
    monkeypatch.setenv("PROA_LLM", "off")
    monkeypatch.setenv("PROA_TRADING", "simulador")
    monkeypatch.setattr("app.bot.chat", lambda *a, **k: "explicación de prueba")
    monkeypatch.setattr("app.iol_mcp.access_token", lambda: None)
    monkeypatch.setattr("app.iol_mcp.authorized", lambda: False)
    monkeypatch.setattr("app.benchmarks.fetch", lambda: [])
    monkeypatch.setattr("app.calendar_events.portfolio_items", lambda positions: [
        CalendarItem(day=date.today() + timedelta(days=40), kind="resultados", symbol="GOOGL", detail="fecha estimada")])
    b = Bot(FakeTelegram(), FakeIOL())
    b.handle({"message": {"text": "/start", "chat": {"id": 7}}})
    return b


def tap(bot, data):
    bot.handle({"callback_query": {"id": "x", "data": data, "message": {"chat": {"id": 7}}}})


def tap_label(bot, prefix):
    """Toca el botón del último mensaje cuyo callback empieza con `prefix`."""
    data = next(d for d in bot.tg.last[1] if d.startswith(prefix))
    tap(bot, data)


def onboard(bot):
    for answer in ("ob:horizonte:largo", "ob:ante_caida_20:espero", "ob:conocimiento:1", "ob:efectivo:money_market"):
        tap(bot, answer)


def test_onboarding_termina_en_el_perfil(bot):
    assert "No es asesoramiento ni una recomendación" in bot.tg.last[0] and "terceros" in bot.tg.last[0]
    tap(bot, "ob:consentimiento:si")
    assert "(1/4)" in bot.tg.last[0] and "consentimiento" in bot.state.answers
    onboard(bot)
    assert "Para mí sos" in bot.tg.last[0]
    tap(bot, "pf:ok")
    assert "de 0 a 100" in bot.tg.last[0]


def test_plata_parada_de_punta_a_punta_coloca_la_caucion(bot):
    onboard(bot)
    assert bot.run_scenario("plata_parada").startswith("Enviado")
    text, buttons = bot.tg.last
    assert "$9.000.000" in text and len(buttons) == 4
    tap_label(bot, "ev:")  # Explicame más
    assert bot.tg.last[0] == "explicación de prueba"
    tap(bot, next(d for d in buttons if d.endswith(":simular")))
    assert "Simulación" in bot.tg.last[0] and "Todavía no operé nada" in bot.tg.last[0]
    assert bot.iol.placed() == []
    tap(bot, next(d for d in buttons if d.endswith(":hacer")))
    tap_label(bot, "am:")  # 25%
    assert "Revisá antes de confirmar" in bot.tg.last[0]
    assert bot.iol.placed() == []  # nada se ejecuta sin confirmar
    tap_label(bot, "ok:")
    assert bot.iol.placed() == [("/broker/repos", {"amount": 2_250_000, "currency": "ARS", "price_type": "market", "term_id": 1})]
    assert bot.state.invested_ars == 2_250_000
    assert "✅" in bot.tg.last[0]


def test_cancelar_no_opera(bot):
    onboard(bot)
    bot.run_scenario("plata_parada")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":hacer")))
    tap_label(bot, "am:")
    tap_label(bot, "ko:")
    assert bot.iol.placed() == [] and "No operé nada" in bot.tg.last[0]


def test_ahora_no_pregunta_el_motivo_y_silencia(bot):
    onboard(bot)
    bot.run_scenario("plata_parada")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":ahora_no")))
    assert len(bot.tg.last[1]) == 3
    tap_label(bot, "no:")  # "La voy a usar pronto"
    assert bot.state.snoozed["plata_parada:ARS"] > TODAY.isoformat()


def test_la_misma_caida_cambia_el_mensaje_pero_no_las_opciones(bot):
    bot.set_persona("sofi")
    assert "Holder de acero" in bot.tg.last[0]
    assert bot.run_scenario("caida").startswith("Enviado")
    sofi_text, sofi = bot.tg.last[0], [d.split(":")[2] for d in bot.tg.last[1]]
    bot.set_persona("tomi")
    assert "Trader inquieto" in bot.tg.last[0]
    assert bot.run_scenario("caida").startswith("Enviado")
    tomi_text, tomi = bot.tg.last[0], [d.split(":")[2] for d in bot.tg.last[1]]
    assert sofi == tomi == ["mantener", "proteger", "comprar_mas", "vender_parte", "explicar", "ahora_no"]
    assert "ponen nervioso" in tomi_text and "ponen nervioso" not in sofi_text  # cambia el tono, no la oferta


def test_vender_una_parte_vende_por_cantidad(bot):
    bot.set_persona("tomi")
    bot.run_scenario("caida")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":vender_parte")))
    tap_label(bot, "am:")  # 25%
    tap_label(bot, "ok:")
    (path, body), = bot.iol.placed()
    assert path == "/broker/orders" and body["side"] == "sell" and body["quantity"] == 29 and "notional" not in body


def test_rotacion_vende_y_compra_del_universo_curado(bot):
    bot.set_persona("sofi")
    assert bot.run_scenario("suba").startswith("Enviado")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":rotar")))
    destino = bot.tg.last[1][0]
    assert destino.split(":")[2] in ("SPY", "QQQ")  # hueco de la cartera: ETFs amplios
    tap(bot, destino)
    tap_label(bot, "am:")  # 10%
    tap_label(bot, "ok:")
    sell, buy = bot.iol.placed()
    assert sell[1]["side"] == "sell" and sell[1]["symbol"] == "GOOGL" and sell[1]["quantity"] == 11
    assert buy[1]["side"] == "buy" and buy[1]["symbol"] == destino.split(":")[2] and buy[1]["notional"] < 11 * 140


def test_piso_de_precio_se_guarda(bot):
    bot.set_persona("sofi")
    bot.run_scenario("suba")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":asegurar")))
    tap_label(bot, "fl:")  # 5% abajo
    assert bot.state.floors == {"GOOGL": 133.0}  # 5% abajo del precio real de la posición (140)


def test_con_mcp_proteger_crea_un_stop_loss_real(bot, monkeypatch):
    calls = []
    monkeypatch.setattr("app.iol_mcp.authorized", lambda: True)
    monkeypatch.setattr("app.iol_mcp.call_tool", lambda name, args=None: calls.append((name, args)) or "{}")
    bot.set_persona("tomi")
    bot.run_scenario("caida")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":proteger")))
    tap(bot, bot.tg.last[1][1])  # 10% abajo
    assert calls == []  # nada se crea sin confirmar
    tap_label(bot, "ok:")
    assert calls == [("create_stop_loss_or_take_profit", {"asset": "GOOGL", "market": "BCBA", "type": "stop_loss",
                                                          "trigger_price": 126.0, "quantity": 119})]


def test_sin_trading_habilitado_no_se_ejecuta(bot, monkeypatch):
    monkeypatch.delenv("PROA_TRADING")
    onboard(bot)
    bot.run_scenario("plata_parada")
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":hacer")))
    tap_label(bot, "am:")
    tap_label(bot, "ok:")
    assert bot.iol.placed() == [] and "no se ejecutó" in bot.tg.last[0]


def test_cuenta_real_sin_caida_no_manda_aviso(bot):
    onboard(bot)
    before = len(bot.tg.sent)
    assert "decide no mandar aviso" in bot.run_scenario("suba") or "no tiene posiciones" in bot.run_scenario("suba")
    assert len(bot.tg.sent) == before


def test_silencio_nocturno():
    from datetime import datetime
    from app.bot import quiet_hours
    assert quiet_hours(datetime(2026, 12, 12, 23, 0)) and quiet_hours(datetime(2026, 12, 13, 3, 0))
    assert not quiet_hours(datetime(2026, 12, 12, 9, 0)) and not quiet_hours(datetime(2026, 12, 12, 17, 30))


def test_las_cauciones_no_bajan_el_riesgo_del_perfil():
    from app.profile import from_history
    from app.snapshot import AssetType
    from tests.factories import pos, snap
    s = snap(positions=[pos("GOOGL", 10, 100, 100, AssetType.CEDEAR), pos("Colocadora en Pesos", 1, 9000, 9000, AssetType.CAUCION)])
    assert from_history(s)[0]["riesgo"] == 100


def test_los_bonos_se_valuan_cada_100_nominales():
    from app.iol_client import parse_position
    bono = parse_position({
        "instrument": {"symbol": "AL30", "type": "TIT. PUBLICOS", "exchange": "BCBA", "currency": "ARS", "lot_size": 100},
        "availability": {"quantity_available": 103, "quantity_held": 0},
        "cost_basis": {"average_entry_price": 84892.14}, "market_value": {"current_price": 84778.04}})
    assert round(bono.cost, 2) == 87438.90  # lo que se pagó de verdad en el simulador
    assert round(bono.value) == 87321


def test_calendario_viaja_a_la_fecha_y_manda_el_aviso(bot):
    from app import calendar_events
    onboard(bot)
    items = {i.kind: calendar_events.item_key(i) for i in reversed(bot.upcoming())}  # el más próximo de cada tipo
    assert bot.run_scenario("calendario", item=items["aguinaldo"]).startswith("Enviado")
    assert "aguinaldo" in bot.tg.last[0] and any(d.endswith(":hacer") for d in bot.tg.last[1])
    status = bot.run_scenario("calendario", item=items["resultados"])
    assert status.startswith("Enviado") and "avanzando 35 días" in status
    assert "GOOGL presenta sus resultados" in bot.tg.last[0]
    tap(bot, next(d for d in bot.tg.last[1] if d.endswith(":proteger")))
    assert "piso" in bot.tg.last[0]
    assert bot.run_scenario("calendario", item="no-existe") == "Esa fecha ya no está en el calendario."


def test_escenario_inactivo_distingue_al_que_operaba_seguido(bot):
    bot.set_persona("tomi")  # vende y recompra en cada caída: opera seguido
    assert bot.run_scenario("inactivo").startswith("Enviado")
    assert "que no operás" in bot.tg.last[0]
    bot.set_persona("sofi")  # compró una vez y no tocó más
    assert "no es un bache" in bot.run_scenario("inactivo")



def test_botones_de_otro_chat_no_hacen_nada(bot):
    onboard(bot)
    perfil, enviados = bot.state.profile.model_copy(deep=True), len(bot.tg.sent)
    for data in ("pf:arriesgado", "ob:ante_caida_20:vendo", "ev:x:simular"):
        bot.handle({"callback_query": {"id": "x", "data": data, "message": {"chat": {"id": 99}}}})
    assert bot.state.profile == perfil and bot.state.answers["ante_caida_20"] == "espero"
    assert len(bot.tg.sent) == enviados and bot.state.chat_id == 7


def test_chat_fijado_no_se_pierde_con_otro_start(bot):
    onboard(bot)
    bot.state.locked = True
    bot.handle({"message": {"text": "/start", "chat": {"id": 99}}})
    assert bot.state.chat_id == 7 and "demo en vivo" in bot.tg.last[0]
    assert bot.state.answers.get("horizonte") == "largo"  # no reinició el onboarding del chat conectado
    bot.state.locked = False
    bot.handle({"message": {"text": "/start", "chat": {"id": 99}}})
    assert bot.state.chat_id == 99
