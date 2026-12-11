"""Synthetic employee profiles for the PayHaq payroll simulator."""

from __future__ import annotations

import random
from dataclasses import dataclass

FIRST_NAMES = [
    "Ravi",
    "Anjali",
    "Suresh",
    "Meena",
    "Arjun",
    "Kavya",
    "Vikram",
    "Priya",
    "Naveen",
    "Lakshmi",
    "Rahul",
    "Deepa",
]
LAST_NAMES = [
    "Kumar",
    "Sharma",
    "Reddy",
    "Nair",
    "Patel",
    "Gowda",
    "Iyer",
    "Singh",
    "Rao",
    "Shetty",
]
DESIGNATIONS = [
    "Software Engineer",
    "Accounts Executive",
    "Sales Associate",
    "Customer Support Associate",
    "Operations Executive",
    "Store Supervisor",
]
DEPARTMENTS = ["Engineering", "Finance", "Sales", "Support", "Operations", "Retail"]


@dataclass
class Profile:
    name: str
    employee_id: str
    designation: str
    department: str
    basic: float
    da: float
    hra: float
    special_allowance: float
    conveyance: float
    overtime_hours: float
    days_in_month: int
    paid_days: int
    lop_days: int
    zone: str
    skill_category: str
    tds: float
    loan: float
    month: int
    year: int


def _month_days(year: int, month: int) -> int:
    import calendar

    return calendar.monthrange(year, month)[1]


def random_profile(rng: random.Random, *, low_wage: bool = False) -> Profile:
    year, month = 2026, rng.choice([10, 11, 12])
    days = _month_days(year, month)
    lop = rng.choices([0, 0, 0, 1, 2], weights=[60, 20, 10, 5, 5], k=1)[0]
    paid = days - lop

    if low_wage:
        basic = rng.randint(10_500, 12_000)
        special = rng.randint(2_000, 3_000)
        skill = "Unskilled"
        zone = "Zone 3"
        overtime_hours = float(rng.choice([0, 0, 4, 8, 12, 16]))
    else:
        basic = rng.randint(15_000, 45_000)
        special = rng.randint(5_000, 15_000)
        skill = rng.choice(["Semi-skilled", "Skilled", "Highly skilled"])
        zone = rng.choice(["Zone 1", "Zone 1", "Zone 2", "Zone 3"])
        overtime_hours = float(rng.choice([0, 0, 0, 4, 8, 10, 16, 20]))

    da = round(basic * rng.choice([0.0, 0.0, 0.05, 0.10]), 2)
    hra = round(basic * 0.40, 2)
    conveyance = 1_600.0
    gross_estimate = basic + da + hra + special + conveyance

    # Keep illustrative clean profiles above the illustrative minimum wage
    # for their zone/skill, so a "clean" payslip is actually clean. The
    # audit still has a real minimum-wage finding path for deliberately
    # underpaid profiles.
    floor = 19_500.0 if low_wage else 32_000.0
    if gross_estimate < floor:
        special += floor - gross_estimate
        gross_estimate = basic + da + hra + special + conveyance

    # Simple illustrative TDS: only meaningful above ₹50k gross, and not
    # audited in v1. It keeps the net-pay arithmetic realistic.
    tds = round(max(0.0, (gross_estimate - 50_000) * 0.05), 2)
    loan = float(rng.choice([0, 0, 0, 500, 1_000, 2_000]))

    return Profile(
        name=f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
        employee_id=f"EMP-{rng.randint(1000, 9999)}",
        designation=rng.choice(DESIGNATIONS),
        department=rng.choice(DEPARTMENTS),
        basic=float(basic),
        da=float(da),
        hra=float(hra),
        special_allowance=float(special),
        conveyance=conveyance,
        overtime_hours=overtime_hours,
        days_in_month=days,
        paid_days=paid,
        lop_days=lop,
        zone=zone,
        skill_category=skill,
        tds=tds,
        loan=loan,
        month=month,
        year=year,
    )
