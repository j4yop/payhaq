"""Karnataka professional tax.

Karnataka's current slab: nil below ₹25,000/month; ₹200/month at ₹25,000+,
with ₹300 in February; annual maximum ₹2,500. Professional tax follows the
state where the employee works, not the employer's registered office.
"""

from __future__ import annotations

from .constants import (
    PT_KARNATAKA_FEBRUARY,
    PT_KARNATAKA_MONTHLY,
    PT_KARNATAKA_THRESHOLD,
)


def karnataka_pt(monthly_gross: float, month: int) -> float:
    """Return the Karnataka professional tax for a month (1–12)."""

    if float(monthly_gross) < PT_KARNATAKA_THRESHOLD:
        return 0.0
    return float(PT_KARNATAKA_FEBRUARY if int(month) == 2 else PT_KARNATAKA_MONTHLY)
