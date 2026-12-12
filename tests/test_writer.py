from app.profile import Profile
from app.snapshot import ActivityKind as K
from app.watchers import idle_cash
from app.writer import DISCLAIMER, render, validate
from tests.factories import act, snap


def evento():
    s = snap(ars=250_000, activities=[act(7, K.DEPOSITO, 250_000)])
    return idle_cash.check(s, Profile())[0]


def test_plantilla_usa_los_numeros_del_evento():
    text = render(evento(), Profile(), seen=[])
    assert "$250.000" in text and "$5.500" in text and "2,2%" in text
    assert "📘" in text and text.endswith(DISCLAIMER)


def test_concepto_ya_visto_no_se_repite():
    assert "📘" not in render(evento(), Profile(), seen=["inflacion_y_tasa"])


def test_validacion_rechaza_numeros_inventados():
    original = render(evento(), Profile(), seen=[])
    assert validate(original, original, set()) is None
    assert "números" in validate(original, original.replace("$5.500", "$7.300"), set())


def test_validacion_rechaza_activos_fuera_del_universo():
    original = render(evento(), Profile(), seen=[])
    assert "activos" in validate(original, original.replace("Info", "Comprá TSLA. Info"), {"GGAL"})


def test_validacion_exige_disclaimer():
    original = render(evento(), Profile(), seen=[])
    assert "disclaimer" in validate(original, original.replace(DISCLAIMER, ""), set())
