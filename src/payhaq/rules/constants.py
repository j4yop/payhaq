"""Statutory constants for the Karnataka-first PayHaq rule pack.

Every constant is date-versioned. When a notification changes, add a new
version and keep the old one for historical payslips. Do not silently edit
a constant that was used to label training data.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleVersion:
    label: str
    effective_from: str
    source: str


# Central + Karnataka rules used by the v0 simulator and audit engine.
PF_CEILING = 25_000.0  # from 17 Sep 2026; was 15,000 before
PF_EMPLOYEE_RATE = 0.12
PF_EMPLOYER_RATE = 0.12

ESI_EMPLOYEE_RATE = 0.0075
ESI_EMPLOYER_RATE = 0.0325
ESI_WAGE_CEILING = 21_000.0
ESI_DISABILITY_CEILING = 25_000.0

PT_KARNATAKA_THRESHOLD = 25_000.0
PT_KARNATAKA_MONTHLY = 200.0
PT_KARNATAKA_FEBRUARY = 300.0
PT_KARNATAKA_ANNUAL_MAX = 2_500.0

LWF_EMPLOYEE_ANNUAL = 50.0
LWF_EMPLOYER_ANNUAL = 100.0

OVERTIME_MULTIPLIER = 2.0
STANDARD_HOURS_PER_DAY = 8.0

VERSIONS = [
    RuleVersion(
        label="pf-ceiling-25000",
        effective_from="2026-09-17",
        source="EPF wage ceiling notification, S.O. 5109(E)",
    ),
    RuleVersion(
        label="code-on-wages-2019",
        effective_from="2025-11-21",
        source="Code on Wages, 2019 (Gazette of India)",
    ),
    RuleVersion(
        label="code-on-wages-central-rules-2026",
        effective_from="2026-05-08",
        source="Code on Wages (Central) Rules, 2026; Form V, Rule 52",
    ),
    RuleVersion(
        label="karnataka-minimum-wages-2026",
        effective_from="2026-05-22",
        source="Karnataka minimum wages notification dated 22 May 2026",
    ),
]
