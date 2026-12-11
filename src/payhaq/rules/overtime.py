"""Overtime rules.

Where the Code on Wages / Karnataka Shops and Establishments Act applies,
overtime is paid at not less than twice the ordinary rate of wages. The
ordinary hourly rate is derived from basic + DA over the paid days.
"""

from __future__ import annotations

from .constants import OVERTIME_MULTIPLIER, STANDARD_HOURS_PER_DAY


def ordinary_hourly_rate(
    basic: float,
    da: float,
    days_in_month: int,
    *,
    hours_per_day: float = STANDARD_HOURS_PER_DAY,
) -> float:
    days = max(1, int(days_in_month))
    return round((float(basic) + float(da)) / (days * hours_per_day), 4)


def overtime_pay(
    basic: float,
    da: float,
    days_in_month: int,
    overtime_hours: float,
    *,
    multiplier: float = OVERTIME_MULTIPLIER,
) -> float:
    if overtime_hours <= 0:
        return 0.0
    rate = ordinary_hourly_rate(basic, da, days_in_month)
    return round(rate * float(overtime_hours) * multiplier, 2)
