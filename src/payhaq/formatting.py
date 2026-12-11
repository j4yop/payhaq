"""Indian number formatting helpers."""

from __future__ import annotations


def format_inr(amount: float, *, with_symbol: bool = True) -> str:
    """Format an amount with Indian digit grouping: ₹1,23,456.78."""

    sign = "-" if amount < 0 else ""
    whole, frac = f"{abs(float(amount)):.2f}".split(".")
    if len(whole) <= 3:
        grouped = whole
    else:
        last3 = whole[-3:]
        rest = whole[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        grouped = ",".join(groups) + "," + last3
    symbol = "₹" if with_symbol else ""
    return f"{sign}{symbol}{grouped}.{frac}"
