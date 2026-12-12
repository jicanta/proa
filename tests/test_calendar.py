from datetime import date

from app import calendar_events as cal
from app.profile import Profile
from app.snapshot import ActivityKind as K, AssetType, CalendarItem
from app.watchers import calendar
from app.writer import render
from tests.factories import act, pos, snap


def test_fechas_fijas():
    items = {(i.day, i.kind, i.detail) for i in cal.fixed_items(date(2026, 12, 12), 400)}
    assert (date(2026, 12, 18), "aguinaldo", "segunda") in items
    assert (date(2027, 6, 30), "aguinaldo", "primera") in items
    assert (date(2026, 12, 31), "trimestre", None) in items
    assert (date(2027, 10, 24), "elecciones", "generales") in items  # cuarto domingo de octubre


def test_fecha_de_resultados_de_nasdaq():
    text = "Alphabet Inc. is estimated to report earnings on  02/03/2027. The upcoming earnings date is derived..."
    assert cal.parse_earnings(text) == date(2027, 2, 3)
    assert cal.parse_earnings("sin fecha") is None


def test_cobros_del_mcp_de_iol():
    raw = '{"ticker": "AL30", "ex_dividend_date": null, "payment_date": "2027-01-09T00:00:00"}'
    assert cal.parse_corporate_events("AL30", raw) == [CalendarItem(day=date(2027, 1, 9), kind="cobro", symbol="AL30", detail="pago")]
    assert cal.parse_corporate_events("AL30", "no es json") == []


def test_aguinaldo_avisa_la_semana_previa_y_ofrece_la_caucion():
    s = snap(ars=500_000, activities=[act(1, K.DEPOSITO, 500_000)], as_of=date(2026, 12, 12))
    events = calendar.check(s, Profile())
    assert [e.facts["tipo"] for e in events] == ["aguinaldo"]
    text = render(events[0], Profile(), seen=[])
    assert "segunda cuota del aguinaldo el viernes 18/12/2026 (en 6 días)" in text
    assert "$500.000 sin invertir" in text and "Tus opciones: simular cuánto rendiría · ponerla a rendir · no hacer nada." in text
    assert calendar.check(snap(ars=500_000, as_of=date(2026, 12, 1)), Profile()) == []  # todavía falta


def test_resultados_solo_si_tiene_el_activo():
    item = CalendarItem(day=date(2027, 2, 3), kind="resultados", symbol="GOOGL", detail="fecha estimada")
    con = snap(positions=[pos("GOOGL", 10, 100, 110, AssetType.CEDEAR)], as_of=date(2027, 2, 1))
    con.calendar = [item]
    event = calendar.check(con, Profile())[0]
    text = render(event, Profile(), seen=[])
    assert "GOOGL presenta sus resultados trimestrales el miércoles 03/02/2027 (en 2 días). Es una fecha estimada." in text
    assert event.actions[0].id == "proteger" and "📘 Resultados trimestrales" in text
    sin = snap(as_of=date(2027, 2, 1))
    sin.calendar = [item]
    assert calendar.check(sin, Profile()) == []


def test_elecciones_muestra_el_peso_argentino():
    s = snap(positions=[pos("GGAL", 10, 100, 100), pos("GOOGL", 10, 100, 100, AssetType.CEDEAR)], as_of=date(2027, 10, 12))
    event = next(e for e in calendar.check(s, Profile()) if e.facts["tipo"] == "elecciones")
    assert "elecciones generales el domingo 24/10/2027 (en 12 días)" in render(event, Profile(), seen=[])
    assert event.facts["peso_argentina"] == 0.5
