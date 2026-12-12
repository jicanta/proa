"""Formato argentino de números. Todo número que ve el usuario pasa por acá."""

from datetime import date


def money(x: float, symbol: str = "$") -> str:
    return f"{symbol}{x:,.0f}".replace(",", ".")


def usd(x: float) -> str:
    return money(x, "US$")


def pct(x: float, decimals: int = 1) -> str:
    """0.022 → '2,2%'. Sin decimales si es entero."""
    v = round(x * 100, decimals)
    s = f"{v:.{decimals}f}".rstrip("0").rstrip(".") if decimals else f"{v:.0f}"
    return s.replace(".", ",") + "%"


def day(d: date | str) -> str:
    if isinstance(d, str):
        d = date.fromisoformat(d)
    return d.strftime("%d/%m/%Y")
