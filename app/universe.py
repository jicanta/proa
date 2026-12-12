"""Universo curado: los únicos activos que Proa puede nombrar (AGENTS.md §2.6).

Si el LLM menciona un ticker que no está acá ni en la cartera, el mensaje se rechaza.
TODO (P1): validar cada ticker contra el simulador (`get_asset_info`) y sumar LECAPs vigentes
desde `get_yield_curve_instruments`. Los tickers de LECAP cambian con cada licitación: no hardcodear.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.profile import Profile
from app.snapshot import AssetType, Currency, Snapshot


@dataclass(frozen=True)
class Item:
    symbol: str
    name: str
    category: str
    asset_type: AssetType
    currency: Currency
    sector: str | None = None


CATEGORY_LABEL = {
    "etf_amplio": "ETFs amplios (todo el mercado de EE.UU.)",
    "megacaps": "Megacaps tecnológicas (FANG+)",
    "argentina": "Acciones argentinas (MERVAL)",
    "renta_fija": "Renta fija (bonos)",
    "liquidez": "Efectivo que rinde (caución o FCI money market)",
}

CATEGORY_SHORT = {
    "etf_amplio": "ETFs amplios",
    "megacaps": "megacaps tecnológicas",
    "argentina": "acciones argentinas",
    "renta_fija": "renta fija",
    "liquidez": "efectivo que rinde",
}

UNIVERSE: list[Item] = [
    Item("SPY", "S&P 500 (CEDEAR)", "etf_amplio", AssetType.CEDEAR, Currency.ARS),
    Item("QQQ", "Nasdaq 100 (CEDEAR)", "etf_amplio", AssetType.CEDEAR, Currency.ARS),
    Item("DIA", "Dow Jones (CEDEAR)", "etf_amplio", AssetType.CEDEAR, Currency.ARS),
    Item("AAPL", "Apple (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "tecnologia"),
    Item("MSFT", "Microsoft (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "tecnologia"),
    Item("GOOGL", "Alphabet (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "tecnologia"),
    Item("AMZN", "Amazon (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "consumo"),
    Item("META", "Meta (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "tecnologia"),
    Item("NVDA", "Nvidia (CEDEAR)", "megacaps", AssetType.CEDEAR, Currency.ARS, "tecnologia"),
    Item("GGAL", "Grupo Galicia", "argentina", AssetType.ACCION, Currency.ARS, "bancos"),
    Item("YPFD", "YPF", "argentina", AssetType.ACCION, Currency.ARS, "energia"),
    Item("PAMP", "Pampa Energía", "argentina", AssetType.ACCION, Currency.ARS, "energia"),
    Item("BMA", "Banco Macro", "argentina", AssetType.ACCION, Currency.ARS, "bancos"),
    Item("AL30", "Bonar 2030 (soberano)", "renta_fija", AssetType.BONO, Currency.ARS),
    Item("GD30", "Global 2030 (soberano)", "renta_fija", AssetType.BONO, Currency.ARS),
]
BY_SYMBOL = {i.symbol: i for i in UNIVERSE}


def category_of(symbol: str, asset_type: AssetType) -> str:
    if symbol in BY_SYMBOL:
        return BY_SYMBOL[symbol].category
    return {
        AssetType.ACCION: "argentina",
        AssetType.CEDEAR: "megacaps",
        AssetType.ETF: "etf_amplio",
        AssetType.BONO: "renta_fija",
        AssetType.ON: "renta_fija",
        AssetType.LETRA: "renta_fija",
        AssetType.FCI: "liquidez",
        AssetType.CAUCION: "liquidez",
    }.get(asset_type, "otro")


def exposure(snap: Snapshot) -> dict[str, float]:
    """Peso de cada categoría en la cartera (sin contar el efectivo)."""
    weights: dict[str, float] = {}
    invested = sum(snap.to_ars(p.value, p.currency) for p in snap.positions)
    for p in snap.positions:
        cat = category_of(p.symbol, p.asset_type)
        weights[cat] = weights.get(cat, 0.0) + (snap.to_ars(p.value, p.currency) / invested if invested else 0)
    return weights


@dataclass
class Destination:
    kind: str  # "hueco", "mismo_sector", "renta_fija", "efectivo"
    category: str
    examples: list[str]
    reason: str


def suggest_destinations(snap: Snapshot, profile: Profile, exclude: str, n: int = 3) -> list[Destination]:
    """2-3 destinos para rotar, elegidos por huecos de la cartera y perfil (AGENTS.md §2.6)."""
    held = {p.symbol for p in snap.positions}
    weights = exposure(snap)

    def examples(cat: str, k: int = 2) -> list[str]:
        return [i.symbol for i in UNIVERSE if i.category == cat and i.symbol not in held and i.symbol != exclude][:k]

    # Orden de preferencia de categorías según el riesgo del perfil
    if profile.riesgo < 40:
        prefs = ["renta_fija", "etf_amplio", "argentina", "megacaps"]
    elif profile.riesgo < 70:
        prefs = ["etf_amplio", "renta_fija", "megacaps", "argentina"]
    else:
        prefs = ["etf_amplio", "megacaps", "argentina", "renta_fija"]

    out: list[Destination] = []
    huecos = [c for c in prefs if weights.get(c, 0) < 0.05 and examples(c)]
    if huecos:
        c = huecos[0]
        out.append(Destination("hueco", c, examples(c), f"No tenés nada en {CATEGORY_SHORT[c]}: te diversifica."))

    excluded_item = BY_SYMBOL.get(exclude)
    if profile.riesgo >= 50 and excluded_item and excluded_item.sector:
        same = [i.symbol for i in UNIVERSE if i.sector == excluded_item.sector and i.symbol not in held and i.symbol != exclude][:2]
        if same:
            out.append(Destination("mismo_sector", excluded_item.category, same, "Seguís en el mismo sector, pero repartido en más empresas."))

    if not any(d.category == "renta_fija" for d in out) and examples("renta_fija"):
        out.append(Destination("renta_fija", "renta_fija", examples("renta_fija"), "Guardás parte de la ganancia en algo que se mueve menos."))

    out.append(Destination("efectivo", "liquidez", [], "Tomás la ganancia y la dejás rindiendo hasta decidir."))
    return out[:n]


def allowed_symbols(snap: Snapshot) -> set[str]:
    return set(BY_SYMBOL) | {p.symbol for p in snap.positions}
