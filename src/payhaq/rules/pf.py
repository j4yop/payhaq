"""Provident Fund rules.

PF is 12% of basic + DA, capped at the statutory wage ceiling unless both
sides opt to contribute on higher wages. The ceiling is ₹25,000/month from
17 September 2026 (₹15,000 before that date).
"""

from __future__ import annotations

from .constants import PF_CEILING, PF_EMPLOYEE_RATE, PF_EMPLOYER_RATE


def pf_wages(basic: float, da: float, *, ceiling: float = PF_CEILING, consent: bool = False) -> float:
    """Return the wage base on which PF is calculated."""

    base = max(0.0, float(basic)) + max(0.0, float(da))
    if consent:
        return round(base, 2)
    return round(min(base, ceiling), 2)


def employee_pf(basic: float, da: float, *, ceiling: float = PF_CEILING, consent: bool = False) -> float:
    return round(pf_wages(basic, da, ceiling=ceiling, consent=consent) * PF_EMPLOYEE_RATE, 2)


def employer_pf(basic: float, da: float, *, ceiling: float = PF_CEILING, consent: bool = False) -> float:
    return round(pf_wages(basic, da, ceiling=ceiling, consent=consent) * PF_EMPLOYER_RATE, 2)
