from app.profile import Profile
from app.snapshot import AssetType
from app.watchers import rally
from tests.factories import pos, snap


def test_suba_de_18_con_mas_peso_dispara_y_sugiere_destinos():
    s = snap(positions=[pos("GOOGL", 10, 10_000, 11_800, AssetType.CEDEAR), pos("GGAL", 100, 1_000, 1_000)])
    events = rally.check(s, Profile(riesgo=60))
    assert len(events) == 1
    e = events[0]
    assert e.facts["ganancia_pct"] == 0.18
    assert e.facts["peso_hoy"] > e.facts["peso_al_comprar"]
    destinos = e.facts["destinos"]
    assert [d["category"] for d in destinos] == ["etf_amplio", "renta_fija", "megacaps", "liquidez"]
    assert all("GOOGL" not in d["examples"] for d in destinos)


def test_suba_de_10_no_dispara():
    s = snap(positions=[pos("GOOGL", 10, 10_000, 11_000, AssetType.CEDEAR), pos("GGAL", 100, 1_000, 1_000)])
    assert rally.check(s, Profile()) == []


def test_etf_diversificado_no_dispara():
    s = snap(positions=[pos("SPY", 10, 10_000, 12_000, AssetType.CEDEAR, is_diversified=True),
                        pos("GGAL", 100, 1_000, 1_000)])
    assert rally.check(s, Profile()) == []


def test_la_lista_de_destinos_es_la_misma_para_cualquier_perfil():
    """Elegir activos según el perfil sería asesoramiento: la lista es general."""
    s = snap(positions=[pos("GOOGL", 10, 10_000, 11_800, AssetType.CEDEAR)])
    cauto = rally.check(s, Profile(riesgo=10))[0].facts["destinos"]
    arriesgado = rally.check(s, Profile(riesgo=95))[0].facts["destinos"]
    assert cauto == arriesgado
