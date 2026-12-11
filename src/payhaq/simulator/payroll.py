"""Build a compliant illustrative payslip from a synthetic profile."""

from __future__ import annotations

import calendar

from ..rules.esi import employee_esi, employer_esi
from ..rules.overtime import ordinary_hourly_rate, overtime_pay
from ..rules.pf import employee_pf, employer_pf
from ..rules.pt import karnataka_pt
from ..schema import Employee, Employer, Line, Payslip
from .profiles import Profile


def build_payslip(profile: Profile) -> Payslip:
    ot_amount = overtime_pay(
        profile.basic,
        profile.da,
        profile.days_in_month,
        profile.overtime_hours,
    )
    ot_rate = round(
        ordinary_hourly_rate(profile.basic, profile.da, profile.days_in_month) * 2, 2
    )

    earnings = [
        Line("Basic Salary", round(profile.basic, 2)),
        Line("Dearness Allowance", round(profile.da, 2)),
        Line("House Rent Allowance", round(profile.hra, 2)),
        Line("Special Allowance", round(profile.special_allowance, 2)),
        Line("Conveyance", round(profile.conveyance, 2)),
        Line("Overtime", ot_amount),
    ]
    gross = round(sum(line.amount for line in earnings), 2)

    pf = employee_pf(profile.basic, profile.da)
    esi = employee_esi(gross)
    pt = karnataka_pt(gross, profile.month)
    deductions = [
        Line("Provident Fund (Employee)", pf, "deduction"),
        Line("ESI (Employee)", esi, "deduction"),
        Line("Professional Tax", pt, "deduction"),
        Line("TDS", round(profile.tds, 2), "deduction"),
        Line("Loan / Advance", round(profile.loan, 2), "deduction"),
    ]
    # Keep zero lines in the schema for clarity; the renderer hides them.
    net = round(gross - sum(line.amount for line in deductions), 2)

    employer_contributions = [
        Line("Employer PF", employer_pf(profile.basic, profile.da), "employer"),
        Line("Employer ESI", employer_esi(gross), "employer"),
    ]

    last_day = calendar.monthrange(profile.year, profile.month)[1]
    return Payslip(
        employee=Employee(
            name=profile.name,
            employee_id=profile.employee_id,
            designation=profile.designation,
            department=profile.department,
            uan=f"10{rng_uan(profile.employee_id)}",
            bank_account_masked="XXXXXX" + profile.employee_id[-4:],
        ),
        employer=Employer(),
        pay_month=f"{profile.year}-{profile.month:02d}",
        pay_date=f"{profile.year}-{profile.month:02d}-{last_day:02d}",
        days_in_month=profile.days_in_month,
        paid_days=profile.paid_days,
        lop_days=profile.lop_days,
        earnings=earnings,
        deductions=deductions,
        employer_contributions=employer_contributions,
        gross=gross,
        net=net,
        overtime_hours=profile.overtime_hours,
        overtime_rate=ot_rate,
        state="Karnataka",
        zone=profile.zone,
        scheduled_employment="Shops and Commercial Establishments",
        skill_category=profile.skill_category,
        basic=round(profile.basic, 2),
        da=round(profile.da, 2),
    )


def rng_uan(employee_id: str) -> str:
    """Deterministic 10-digit suffix derived from the employee id."""

    digits = "".join(ch for ch in employee_id if ch.isdigit())
    return (digits * 3)[:10].ljust(10, "0")


def recalculate(payslip: Payslip) -> Payslip:
    """Recompute gross/net after a mutation."""

    payslip.gross = round(sum(line.amount for line in payslip.earnings), 2)
    payslip.net = round(
        payslip.gross - sum(line.amount for line in payslip.deductions), 2
    )
    return payslip
