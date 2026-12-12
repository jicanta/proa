from app.profile import Onboarding, Profile, build_profile
from app.snapshot import ActivityKind as K
from tests.factories import act, bars, flat, pos, snap

# Historia con dos caídas fuertes de GGAL: a ~200 y ~100 ruedas de hoy
CLOSES = flat(60) + [100 - 3 * k for k in range(1, 6)] + [85 + k for k in range(1, 16)] + flat(80) \
    + [100 - 3 * k for k in range(1, 6)] + [85 + k for k in range(1, 16)] + flat(100)
HIST = {"GGAL": bars(CLOSES)}


def test_holder_que_no_vendio_en_las_caidas():
    s = snap(positions=[pos("GGAL", 100, 100, 100)], activities=[act(400, K.COMPRA, 10_000, symbol="GGAL")],
             history=HIST)
    p = build_profile(s, None)
    assert p.temperamento > 60
    assert any("no vendiste" in e for e in p.evidence)


def test_nervioso_que_vendio_en_las_caidas_y_dijo_que_no():
    caidas = [b.date for b in HIST["GGAL"] if b.close == 88]  # fondos de cada caída
    from tests.factories import TODAY
    acts = [act(400, K.COMPRA, 10_000, symbol="GGAL")] + \
        [act((TODAY - d).days, K.VENTA, 1_000, symbol="GGAL") for d in caidas]
    s = snap(positions=[pos("GGAL", 100, 100, 100)], activities=acts, history=HIST)
    onb = Onboarding(horizonte="largo", ante_caida_20="compro_mas", conocimiento=1, efectivo="money_market")
    p = build_profile(s, onb)
    assert p.temperamento < 40
    assert any("Te voy a cuidar" in e for e in p.evidence)


def test_arquetipos():
    assert Profile(riesgo=20, liquidez=80).archetype.endswith("Ahorrista cauto")
    assert Profile(riesgo=20, liquidez=90, temperamento=90, rotacion=10).archetype.endswith("Holder de acero")
    assert Profile(rotacion=80, temperamento=20).archetype.endswith("Trader inquieto")
    assert Profile(temperamento=90, rotacion=10).archetype.endswith("Holder de acero")
    assert Profile(conocimiento=3).archetype.endswith("Estratega")
    assert Profile().archetype.endswith("Explorador")


def test_update_mueve_un_poco():
    p = Profile(temperamento=50)
    p.update("temperamento", 100)
    assert p.temperamento == 60
    p.update("temperamento", 0, manual=True)
    assert p.temperamento == 24
