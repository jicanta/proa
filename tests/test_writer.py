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


def test_el_texto_nombra_las_mismas_opciones_que_los_botones():
    from app.watchers import drawdown
    from tests.factories import bars, flat, pos
    closes = flat(250) + [100 * (1 - 0.2 * k / 5) for k in range(1, 6)]
    s = snap(ars=50_000, positions=[pos("GGAL", 100, 100, closes[-1])], history={"GGAL": bars(closes)})
    nervioso = render(drawdown.check(s, Profile(temperamento=10))[0], Profile(temperamento=10), seen=[])
    holder = render(drawdown.check(s, Profile(temperamento=95))[0], Profile(temperamento=95), seen=[])
    opciones = "Tus opciones: mantener y no tocar nada · proteger con un stop loss (una venta automática si baja de un piso que elegís) · comprar más · vender una parte."
    assert opciones in nervioso and opciones in holder  # mismas opciones para todos
    assert "ponen nervioso" in nervioso and "ponen nervioso" not in holder  # cambia el tono, no la oferta


def test_tasas_de_referencia_se_calculan_con_las_dos_ultimas_cuotapartes():
    from app.benchmarks import compute
    last = [{"fondo": "Mercado Fondo - Clase A", "fecha": "2026-12-14", "vcp": 100.16},
            {"fondo": "Cocos Ahorro - Clase A", "fecha": "2026-12-14", "vcp": 50.0},
            {"fondo": "Otro fondo", "fecha": "2026-12-14", "vcp": 9.0}]
    prev = [{"fondo": "Mercado Fondo - Clase A", "fecha": "2026-12-11", "vcp": 100.0},
            {"fondo": "Cocos Ahorro - Clase A", "fecha": "2026-12-14", "vcp": 49.9}]
    refs = compute(last, prev)
    assert [(r.label, r.tna) for r in refs] == [("Mercado Pago", 0.1947)]  # 0,16% en 3 días; Cocos se descarta (misma fecha)


def test_plata_parada_compara_con_otras_cuentas():
    from app.snapshot import RateQuote
    s = snap(ars=250_000, activities=[act(7, K.DEPOSITO, 250_000)])
    s.benchmarks = [RateQuote(id="ref:Mercado Pago", label="Mercado Pago", tna=0.195), RateQuote(id="ref:Cocos", label="Cocos", tna=0.185)]
    text = render(idle_cash.check(s, Profile())[0], Profile(), seen=[])
    assert "fondos de dinero de otras cuentas: Mercado Pago 19,5% · Cocos 18,5%" in text
    assert "No son productos iguales" in text and "más que cualquiera" not in text  # compara sin declarar un ganador


def test_validacion_rechaza_lenguaje_de_recomendacion():
    original = render(evento(), Profile(), seen=[])
    for frase in ("Te conviene ponerla a rendir.", "Deberías invertirla.", "Lo mejor es una caución.", "Te recomiendo la caución."):
        assert "recomendación" in validate(original, original.replace("Info educativa", frase + " Info educativa"), set())


def test_no_hacer_nada_siempre_es_una_opcion():
    assert "· no hacer nada." in render(evento(), Profile(), seen=[])
