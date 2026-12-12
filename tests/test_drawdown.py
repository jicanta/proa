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


def test_holder_recibe_el_dato_del_precio_por_caida_de_7():
    """No llega a su umbral de caída, pero se le avisa distinto: el dato del precio, sin recomendar."""
    events = drawdown.check(snap_con_caida(-0.07), Profile(temperamento=95))
    assert [e.facts["enfoque"] for e in events] == ["precio"]
    from app.writer import render, validate
    text = render(events[0], Profile(temperamento=95), seen=[])
    assert text.startswith("📊 GGAL: dato de precio") and "Tu precio promedio de compra" in text
    assert "no dice si va a subir o a seguir bajando" in text and "ponen nervioso" not in text and "📘" not in text
    assert validate(text, text, {"GGAL"}) is None
    assert "recomendación" in validate(text, text.replace("Info educativa", "Es una buena oportunidad de compra. Info educativa"), {"GGAL"})


def test_perfil_intermedio_no_recibe_aviso_por_caida_de_7():
    assert drawdown.check(snap_con_caida(-0.07), Profile(temperamento=50)) == []


def test_holder_si_recibe_aviso_por_caida_de_18():
    events = drawdown.check(snap_con_caida(-0.18), Profile(temperamento=95))
    assert len(events) == 1
    assert events[0].actions[0].id == "mantener"


def test_las_opciones_son_las_mismas_para_cualquier_perfil():
    """El perfil cambia cuándo se avisa, no qué se ofrece (no es una recomendación personalizada)."""
    nervioso = [a.id for a in drawdown.check(snap_con_caida(-0.2), Profile(temperamento=10))[0].actions]
    holder = [a.id for a in drawdown.check(snap_con_caida(-0.2), Profile(temperamento=95))[0].actions]
    assert nervioso == holder == ["mantener", "proteger", "comprar_mas", "vender_parte", "explicar", "ahora_no"]


def test_el_mensaje_del_nervioso_y_el_del_holder_son_bien_distintos():
    from app.writer import render
    caida = snap_con_caida(-0.07)
    tomi = render(drawdown.check(caida, Profile(temperamento=10))[0], Profile(temperamento=10), seen=[])
    sofi = render(drawdown.check(caida, Profile(temperamento=95))[0], Profile(temperamento=95), seen=[])
    assert tomi.startswith("📉") and "ponen nervioso" in tomi and "últimos 3 años" in tomi and "📘" in tomi
    assert sofi.startswith("📊") and "•" in sofi and "últimos 3 años" not in sofi
    compartidas = set(tomi.split("\n")) & set(sofi.split("\n")) - {""}
    assert all(line.startswith(("Tus opciones", "Info educativa")) for line in compartidas)  # solo comparten opciones y cierre
