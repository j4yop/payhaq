"""Karnataka minimum-wage lookup.

The rates below are ILLUSTRATIVE, derived from the Karnataka notification
dated 22 May 2026 for "Shops and Commercial Establishments" across three
zones. Minimum wages are notified per scheduled employment, zone, and skill
category, and are revised periodically. Replace these values with the exact
notification for the employment you are auditing before using the output.

The audit treats an unknown employment/zone/skill as "no check possible"
rather than inventing a rate.
"""

from __future__ import annotations

from typing import Any

# Illustrative only. Source: Karnataka minimum wages notification, 22 May 2026.
# Verify the exact scheduled employment, zone, and skill category before use.
MINIMUM_WAGES: dict[str, dict[str, dict[str, float]]] = {
    "Shops and Commercial Establishments": {
        "Zone 1": {
            "Unskilled": 23376.43,
            "Semi-skilled": 26744.87,
            "Skilled": 28285.47,
            "Highly skilled": 31114.02,
        },
        "Zone 2": {
            "Unskilled": 21251.30,
            "Semi-skilled": 24313.52,
            "Skilled": 25714.31,
            "Highly skilled": 28285.47,
        },
        "Zone 3": {
            "Unskilled": 19319.36,
            "Semi-skilled": 22101.06,
            "Skilled": 23375.02,
            "Highly skilled": 25714.31,
        },
    }
}


def get_minimum_wage(
    scheduled_employment: str,
    zone: str,
    skill_category: str,
) -> float | None:
    """Return the illustrative monthly minimum wage, or None if unknown."""

    employment = MINIMUM_WAGES.get(scheduled_employment)
    if not employment:
        return None
    zone_rates = employment.get(zone)
    if not zone_rates:
        return None
    return zone_rates.get(skill_category)


def minimum_wage_check(
    monthly_gross: float,
    scheduled_employment: str,
    zone: str,
    skill_category: str,
) -> dict[str, Any]:
    rate = get_minimum_wage(scheduled_employment, zone, skill_category)
    if rate is None:
        return {"checked": False, "rate": None, "ok": True, "shortfall": 0.0}
    shortfall = round(max(0.0, rate - float(monthly_gross)), 2)
    return {
        "checked": True,
        "rate": rate,
        "ok": shortfall == 0.0,
        "shortfall": shortfall,
    }
