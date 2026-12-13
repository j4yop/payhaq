"""Deterministic audit engine.

Given a structured Payslip, compute the expected statutory amounts and
compare them with the payslip lines. The model's job is to produce the
structured Payslip from a messy document; this engine's job is to verify
the arithmetic and the statutory limits.
"""

from __future__ import annotations

import re

from ..formatting import format_inr
from ..schema import Audit, Finding, Line, Payslip, line_amount
from .esi import employee_esi, esi_applicable
from .form_v import missing_form_v_fields
from .minimum_wage import minimum_wage_check
from .overtime import overtime_pay
from .pf import employee_pf
from .pt import karnataka_pt

# Citations are deliberately short and stable. Keep the long-form source in
# docs/RULES.md and link to the official gazette there.
RULE_PF = "Code on Social Security, 2020; EPF Scheme; PF ceiling ₹25,000 (17 Sep 2026)"
RULE_ESI = "Code on Social Security, 2020; ESI 0.75% up to ₹21,000 gross"
RULE_PT = "Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976"
RULE_OT = "Code on Wages, 2019; Karnataka Shops and Establishments Act, 1961"
RULE_MW = "Code on Wages, 2019; Karnataka minimum wages notification dated 22 May 2026"
RULE_FORM_V = "Code on Wages (Central) Rules, 2026, Rule 52, Form V"
RULE_DEDUCTION = "Code on Wages, 2019, deduction provisions"


def _month_from_pay_month(pay_month: str) -> int:
    try:
        return int(pay_month.split("-")[1])
    except (IndexError, ValueError):
        return 1


def _overtime_amount(lines: list[Line]) -> float:
    """Match "Overtime" or a standalone "OT", never "Other Allowances"."""

    for line in lines:
        label = line.label.lower()
        if "overtime" in label or re.search(r"\bot\b", label):
            return float(line.amount)
    return 0.0


def audit_payslip(payslip: Payslip, *, check_minimum_wage: bool = False) -> Audit:
    """Audit the six core error types.

    Minimum wage is opt-in: the standard payslip renderer does not carry
    zone/skill, so the model or parser can only guess them. Treat it as an
    illustrative extra, never a default finding.
    """
    findings: list[Finding] = []
    month = _month_from_pay_month(payslip.pay_month)

    # 1. Provident Fund: correct base is basic + DA, capped at ₹25,000
    # unless both sides opted for higher wages.
    expected_pf = employee_pf(
        payslip.basic,
        payslip.da,
        consent=payslip.pf_consent_for_higher_wages,
    )
    actual_pf = line_amount(payslip.deductions, "provident fund", "pf")
    if actual_pf > 0 and abs(actual_pf - expected_pf) > 0.5:
        # An excess PF deduction reduces take-home; a shortfall is a
        # compliance issue but not an underpayment to the employee.
        delta = round(actual_pf - expected_pf, 2)
        if delta > 0:
            findings.append(
                Finding(
                    error_type="pf_wrong_base",
                    expected=expected_pf,
                    actual=actual_pf,
                    delta=delta,
                    rule=RULE_PF,
                    evidence=(
                        f"PF is {format_inr(actual_pf)} but 12% of basic+DA "
                        f"(capped at ₹25,000) is {format_inr(expected_pf)}."
                    ),
                )
            )

    # 2. ESI: only where gross ≤ ₹21,000 (₹25,000 for disability).
    actual_esi = line_amount(payslip.deductions, "esi", "employees state insurance")
    if actual_esi > 0 and not esi_applicable(payslip.gross):
        findings.append(
            Finding(
                error_type="esi_wrongly_deducted",
                expected=0.0,
                actual=actual_esi,
                delta=round(actual_esi, 2),
                rule=RULE_ESI,
                evidence=(
                    f"ESI of {format_inr(actual_esi)} was deducted, but gross "
                    f"wages of {format_inr(payslip.gross)} exceed the ₹21,000 ceiling."
                ),
            )
        )
    else:
        expected_esi = employee_esi(payslip.gross)
        if actual_esi > 0 and abs(actual_esi - expected_esi) > 0.5:
            delta = round(actual_esi - expected_esi, 2)
            if delta > 0:
                findings.append(
                    Finding(
                        error_type="esi_wrong_rate",
                        expected=expected_esi,
                        actual=actual_esi,
                        delta=delta,
                        rule=RULE_ESI,
                        evidence=(
                            f"ESI is {format_inr(actual_esi)} but 0.75% of gross "
                            f"is {format_inr(expected_esi)}."
                        ),
                    )
                )

    # 3. Karnataka professional tax.
    expected_pt = karnataka_pt(payslip.gross, month)
    actual_pt = line_amount(payslip.deductions, "professional tax", "pt")
    if abs(actual_pt - expected_pt) > 0.5:
        delta = round(actual_pt - expected_pt, 2)
        findings.append(
            Finding(
                error_type="professional_tax_wrong",
                expected=expected_pt,
                actual=actual_pt,
                delta=delta if delta > 0 else 0.0,
                rule=RULE_PT,
                evidence=(
                    f"Professional tax is {format_inr(actual_pt)} but Karnataka "
                    f"requires {format_inr(expected_pt)} for this gross and month."
                ),
            )
        )

    # 4. Overtime: twice the ordinary rate.
    expected_ot = overtime_pay(
        payslip.basic,
        payslip.da,
        payslip.days_in_month,
        payslip.overtime_hours,
    )
    actual_ot = _overtime_amount(payslip.earnings)
    if payslip.overtime_hours > 0 and actual_ot < expected_ot - 0.5:
        findings.append(
            Finding(
                error_type="overtime_not_double",
                expected=expected_ot,
                actual=actual_ot,
                delta=round(expected_ot - actual_ot, 2),
                rule=RULE_OT,
                evidence=(
                    f"Overtime is {format_inr(actual_ot)} for "
                    f"{payslip.overtime_hours:g} hours; twice the ordinary rate "
                    f"is {format_inr(expected_ot)}."
                ),
            )
        )

    # 5. Unauthorised deductions. A v1 allow-list is deliberately narrow.
    for line in payslip.deductions:
        label = line.label.lower()
        if any(k in label for k in ("uniform", "security deposit", "tool", "fine")):
            findings.append(
                Finding(
                    error_type="unauthorized_deduction",
                    expected=0.0,
                    actual=float(line.amount),
                    delta=round(float(line.amount), 2),
                    rule=RULE_DEDUCTION,
                    evidence=(
                        f"{line.label} of {format_inr(line.amount)} is not an "
                        "authorised statutory deduction."
                    ),
                )
            )

    # 6. Minimum wage: opt-in and illustrative. The renderer does not carry
    # zone/skill, so a model cannot extract them reliably.
    if check_minimum_wage:
        mw = minimum_wage_check(
            payslip.gross,
            payslip.scheduled_employment,
            payslip.zone,
            payslip.skill_category,
        )
        if mw["checked"] and not mw["ok"]:
            findings.append(
                Finding(
                    error_type="minimum_wage_violation",
                    expected=float(mw["rate"]),
                    actual=round(payslip.gross, 2),
                    delta=float(mw["shortfall"]),
                    rule=RULE_MW,
                    evidence=(
                        f"Gross wages of {format_inr(payslip.gross)} are below the "
                        f"illustrative minimum wage of {format_inr(mw['rate'])} for "
                        f"{payslip.scheduled_employment}, {payslip.zone}, "
                        f"{payslip.skill_category}."
                    ),
                )
            )

    # 7. Form V completeness. This is a compliance finding, not a rupee
    # underpayment; delta stays zero.
    missing = missing_form_v_fields(payslip)
    if missing:
        findings.append(
            Finding(
                error_type="form_v_missing_fields",
                expected=0.0,
                actual=0.0,
                delta=0.0,
                rule=RULE_FORM_V,
                evidence="Missing Form V fields: " + ", ".join(missing),
                confidence=1.0,
            )
        )

    total = round(sum(max(f.delta, 0.0) for f in findings), 2)
    if not findings:
        summary = "No issues found. This payslip matches the checked rules."
    else:
        summary = (
            f"{len(findings)} finding(s); {format_inr(total)} may be owed. "
            "This is an audit, not legal advice."
        )

    return Audit(
        findings=findings,
        total_underpayment=total,
        clean=not findings,
        summary=summary,
    )
