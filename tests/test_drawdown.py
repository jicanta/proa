from app.profile import Profile
from app.watchers import drawdown
from tests.factories import bars, flat, pos, snap


def snap_con_caida(caida: float):
    closes = flat(250) + [100 * (1 + caida * k / 5) for k in range(1, 6)]
    return snap(ars=50_000, positions=[pos("GGAL", 100, 100, closes[-1])], history={"GGAL": bars(closes)})


def test_nervioso_recibe_aviso_por_caida_de_7():
    events = drawdown.check(snap_con_caida(-0.07), Profile(temperamento=10))
    assert len(events) == 1
    assert events[0].facts["caida"] < -0.06


def test_holder_no_recibe_aviso_por_caida_de_7():
    assert drawdown.check(snap_con_caida(-0.07), Profile(temperamento=95)) == []


def test_holder_si_recibe_aviso_por_caida_de_18():
    events = drawdown.check(snap_con_caida(-0.18), Profile(temperamento=95))
    assert len(events) == 1
    assert events[0].actions[0].id == "mantener"


def test_las_opciones_son_las_mismas_para_cualquier_perfil():
    """El perfil cambia cuándo se avisa, no qué se ofrece (no es una recomendación personalizada)."""
    nervioso = [a.id for a in drawdown.check(snap_con_caida(-0.2), Profile(temperamento=10))[0].actions]
    holder = [a.id for a in drawdown.check(snap_con_caida(-0.2), Profile(temperamento=95))[0].actions]
    assert nervioso == holder == ["mantener", "proteger", "comprar_mas", "vender_parte", "explicar", "ahora_no"]
