from datetime import date, timedelta

from app.profile import Profile
from app.snapshot import ActivityKind as K, AssetType
from app.watchers import inactivity
from app.writer import render
from tests.factories import TODAY, act, bars, pos, snap


def cuenta(dias_sin_operar, operaciones):
    acts = [act(dias_sin_operar + 10 * i, K.COMPRA if i % 2 else K.VENTA, 50_000, symbol="GOOGL") for i in range(operaciones)]
    closes = [100.0] * 200 + [110.0] * 5
    return snap(ars=300_000, positions=[pos("GOOGL", 10, 100, 110, AssetType.CEDEAR)], activities=acts, history={"GOOGL": bars(closes)})


def test_avisa_al_que_operaba_seguido_y_lleva_un_mes_sin_operar():
    event = inactivity.check(cuenta(31, 4), Profile())[0]
    assert event.facts["dias"] == 31 and event.facts["operaciones_previas"] == 4
    assert event.facts["cambio_pct"] == 0.1 and event.facts["cambio_ars"] == 100  # 10 unidades: de $100 a $110
    text = render(event, Profile(), seen=[])
    assert "Hace 31 días que no operás, y venías operando seguido: hiciste 4 operaciones" in text
    assert "Mientras no mirabas: lo que tenés invertido vale $1.100, $100 más que ese día (GOOGL +10%)" in text
    assert "Además tenés $300.000 sin invertir." in text and "· no hacer nada." in text


def test_no_avisa_antes_del_mes():
    assert inactivity.check(cuenta(20, 4), Profile()) == []


def test_no_avisa_al_que_nunca_opero_seguido():
    """Para un holder, un mes sin operar no es un bache."""
    assert inactivity.check(cuenta(200, 1), Profile()) == []


def test_la_persona_demo_no_hereda_las_operaciones_de_la_cuenta_real():
    from app import personas
    from tests.test_bot import CLOSES
    real = snap(ars=1_000_000, history={"GOOGL": bars(CLOSES)},
                activities=[act(0, K.DEPOSITO, 1_000_000), act(0, K.COMPRA, 80_000, symbol="AL30"),
                            act(0, K.CAUCION_COLOCACION, 100_000), act(0, K.CAUCION_COLOCACION, 200_000)])
    sofi = personas.apply(personas.PERSONAS["sofi"], real)
    assert {a.symbol for a in sofi.activities if a.kind in inactivity.OPERATIONS} == {"GOOGL"}
    assert inactivity.check(sofi, Profile()) == []  # compró una vez: un mes sin operar no es un bache
