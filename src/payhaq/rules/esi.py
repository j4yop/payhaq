"""Employees' State Insurance (ESI) rules.

Employee contribution is 0.75% of gross wages; employer contribution is
3.25%. ESI applies where gross wages are ₹21,000/month or less (₹25,000
for a person with a disability). Contributions round up to the next rupee.
"""

from __future__ import annotations

import math

from .constants import (
    ESI_DISABILITY_CEILING,
    ESI_EMPLOYEE_RATE,
    ESI_EMPLOYER_RATE,
    ESI_WAGE_CEILING,
)


def esi_applicable(gross: float, *, disability: bool = False) -> bool:
    ceiling = ESI_DISABILITY_CEILING if disability else ESI_WAGE_CEILING
    return 0.0 < float(gross) <= ceiling


def employee_esi(gross: float, *, disability: bool = False) -> float:
    if not esi_applicable(gross, disability=disability):
        return 0.0
    return float(math.ceil(float(gross) * ESI_EMPLOYEE_RATE))


def employer_esi(gross: float, *, disability: bool = False) -> float:
    if not esi_applicable(gross, disability=disability):
        return 0.0
    return float(math.ceil(float(gross) * ESI_EMPLOYER_RATE))
