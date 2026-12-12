from app.profile import Profile
from app.snapshot import ActivityKind as K, Currency
from app.watchers import idle_cash
from tests.factories import act, pos, snap


def kinds(events):
    return [e.facts["tipo"] for e in events]


def test_principal_dispara_con_250k_parados_hace_una_semana():
    s = snap(ars=250_000, activities=[act(7, K.DEPOSITO, 250_000)])
    events = idle_cash.check(s, Profile())
    assert kinds(events) == ["principal"]
    e = events[0]
    assert e.facts["dias_habiles"] == 5
    assert e.facts["perdida_mensual"] == 5_500  # 2,2% de 250k
    assert {o["id"] for o in e.facts["opciones"]} == {"caucion_1d", "fci_mm"}


def test_no_dispara_si_la_plata_llego_hace_2_dias_habiles():
    s = snap(ars=250_000, activities=[act(2, K.DEPOSITO, 250_000)])
    assert idle_cash.check(s, Profile()) == []


def test_umbral_es_2_por_ciento_en_cuentas_grandes():
    # cuenta de 10M: umbral = 200k → 150k parados no alcanzan para el principal
    s = snap(ars=150_000, positions=[pos("GGAL", 1000, 9850, 9850)], activities=[act(10, K.VENTA, 150_000)])
    assert idle_cash.threshold_ars(s) == 200_000
    assert kinds(idle_cash.check(s, Profile())) == ["suave"]


def test_suave_respeta_el_piso_de_1000():
    s = snap(ars=800, positions=[pos("GGAL", 10, 100, 100)], activities=[act(30, K.COMPRA, 1000)])
    assert idle_cash.check(s, Profile()) == []


def test_plata_reservada_no_cuenta():
    s = snap(ars=250_000, activities=[act(7, K.VENTA, 250_000)])
    assert idle_cash.check(s, Profile(), reserved_ars=250_000) == []


def test_usd_de_ahorro_no_se_toca():
    s = snap(usd=1_000, activities=[act(60, K.DEPOSITO, 1_000, Currency.USD)])
    assert [e for e in idle_cash.check(s, Profile()) if e.facts["moneda"] == "USD"] == []


def test_usd_de_dividendos_si_cuenta():
    s = snap(usd=1_000, activities=[act(60, K.DEPOSITO, 900, Currency.USD),
                                    act(20, K.DIVIDENDO, 100, Currency.USD),
                                    act(10, K.CAUCION_VENCIMIENTO, 400, Currency.USD)])
    # 500 USD × 1000 = 500k ARS ≥ umbral
    usd = [e for e in idle_cash.check(s, Profile()) if e.facts["moneda"] == "USD"]
    assert usd and usd[0].facts["monto"] == 500


def test_perfil_liquido_ve_primero_el_fci():
    s = snap(ars=250_000, activities=[act(7, K.DEPOSITO, 250_000)])
    liquido = idle_cash.check(s, Profile(liquidez=80))[0].facts["opciones"]
    no_liquido = idle_cash.check(s, Profile(liquidez=20))[0].facts["opciones"]
    assert liquido[0]["id"] == "fci_mm"
    assert no_liquido[0]["id"] == "caucion_1d"
