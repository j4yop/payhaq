"""Inject known payroll errors into a compliant payslip.

Each injector returns (mutated_payslip, finding). The finding is the exact
ground truth used to label the training row and to score the audit.
"""

from __future__ import annotations

import copy
import math
import random

from ..rules.overtime import overtime_pay
from ..rules.pf import employee_pf
from ..rules.pt import karnataka_pt
from ..schema import Finding, Line, Payslip
from .payroll import recalculate, refresh_esi_pt

ERROR_TYPES = [
    "pf_wrong_base",
    "esi_wrongly_deducted",
    "professional_tax_wrong",
    "overtime_not_double",
    "unauthorized_deduction",
    "form_v_missing_fields",
]


def _set_line(lines: list[Line], label: str, amount: float, kind: str) -> None:
    for line in lines:
        if label.lower() in line.label.lower():
            line.amount = round(float(amount), 2)
            return
    lines.append(Line(label, round(float(amount), 2), kind))


def inject_pf_wrong_base(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    expected = employee_pf(p.basic, p.da)
    actual = round(p.gross * 0.12, 2)
    _set_line(p.deductions, "Provident Fund", actual, "deduction")
    recalculate(p)
    return p, Finding(
        error_type="pf_wrong_base",
        expected=expected,
        actual=actual,
        delta=round(max(0.0, actual - expected), 2),
        rule="Code on Social Security, 2020; PF is 12% of basic + DA, capped at ₹25,000",
        evidence="PF was calculated on gross instead of basic + DA.",
    )


def inject_esi_wrongly_deducted(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    actual = float(math.ceil(p.gross * 0.0075))
    _set_line(p.deductions, "ESI", actual, "deduction")
    recalculate(p)
    return p, Finding(
        error_type="esi_wrongly_deducted",
        expected=0.0,
        actual=actual,
        delta=actual,
        rule="Code on Social Security, 2020; ESI applies only up to ₹21,000 gross",
        evidence="ESI was deducted even though gross is above the ₹21,000 ceiling.",
    )


def inject_professional_tax_wrong(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    month = int(p.pay_month.split("-")[1])
    expected = karnataka_pt(p.gross, month)
    actual = (expected + 100.0) if expected > 0 else 200.0
    _set_line(p.deductions, "Professional Tax", actual, "deduction")
    recalculate(p)
    return p, Finding(
        error_type="professional_tax_wrong",
        expected=expected,
        actual=actual,
        delta=round(max(0.0, actual - expected), 2),
        rule="Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976",
        evidence="Professional tax does not match the Karnataka slab for this gross/month.",
    )


def inject_overtime_not_double(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    if p.overtime_hours <= 0:
        p.overtime_hours = 10.0
    expected = overtime_pay(p.basic, p.da, p.days_in_month, p.overtime_hours, multiplier=2.0)
    actual = overtime_pay(p.basic, p.da, p.days_in_month, p.overtime_hours, multiplier=1.0)
    _set_line(p.earnings, "Overtime", actual, "earning")
    recalculate(p)
    refresh_esi_pt(p)
    return p, Finding(
        error_type="overtime_not_double",
        expected=expected,
        actual=actual,
        delta=round(max(0.0, expected - actual), 2),
        rule="Code on Wages, 2019; Karnataka Shops and Establishments Act, 1961",
        evidence="Overtime was paid at the ordinary rate, not twice the ordinary rate.",
    )


def inject_unauthorized_deduction(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    amount = 500.0
    p.deductions.append(Line("Uniform Deposit", amount, "deduction"))
    recalculate(p)
    return p, Finding(
        error_type="unauthorized_deduction",
        expected=0.0,
        actual=amount,
        delta=amount,
        rule="Code on Wages, 2019, deduction provisions",
        evidence="A uniform deposit is not an authorised statutory deduction.",
    )


def inject_form_v_missing(payslip: Payslip) -> tuple[Payslip, Finding]:
    p = copy.deepcopy(payslip)
    p.employee.uan = ""
    p.employee.bank_account_masked = ""
    return p, Finding(
        error_type="form_v_missing_fields",
        expected=0.0,
        actual=0.0,
        delta=0.0,
        rule="Code on Wages (Central) Rules, 2026, Rule 52, Form V",
        evidence="The wage slip is missing the UAN and bank account fields.",
        confidence=1.0,
    )


INJECTORS = {
    "pf_wrong_base": inject_pf_wrong_base,
    "esi_wrongly_deducted": inject_esi_wrongly_deducted,
    "professional_tax_wrong": inject_professional_tax_wrong,
    "overtime_not_double": inject_overtime_not_double,
    "unauthorized_deduction": inject_unauthorized_deduction,
    "form_v_missing_fields": inject_form_v_missing,
}


def applicable_errors(payslip: Payslip) -> list[str]:
    errors = ["unauthorized_deduction", "form_v_missing_fields"]
    if payslip.gross > 21_000:
        errors.append("esi_wrongly_deducted")
    errors.append("professional_tax_wrong")
    errors.append("pf_wrong_base")
    errors.append("overtime_not_double")
    return errors


def inject_random_error(
    payslip: Payslip, rng: random.Random
) -> tuple[Payslip, Finding | None]:
    """Inject one applicable error, or return the clean payslip."""

    choices = applicable_errors(payslip)
    error_type = rng.choice(choices)
    return INJECTORS[error_type](payslip)
