"""Form V wage-slip completeness checks.

Rule 52 of the Code on Wages (Central) Rules, 2026 prescribes Form V. The
exact state format can differ, but these are the core fields an employee
needs to verify their pay. Missing fields are a compliance finding, not a
rupee underpayment.
"""

from __future__ import annotations

from ..schema import Payslip


def missing_form_v_fields(payslip: Payslip) -> list[str]:
    missing: list[str] = []

    if not payslip.employer.name.strip():
        missing.append("employer name")
    if not payslip.employer.address.strip():
        missing.append("employer address")
    if not payslip.employee.name.strip():
        missing.append("employee name")
    if not payslip.employee.uan.strip():
        missing.append("UAN")
    if not payslip.employee.bank_account_masked.strip():
        missing.append("bank account")
    if not payslip.pay_month.strip():
        missing.append("wage period")
    if not payslip.pay_date.strip():
        missing.append("date of payment")
    if payslip.paid_days <= 0:
        missing.append("paid days")
    if payslip.basic <= 0:
        missing.append("basic wage")
    if not payslip.earnings:
        missing.append("earnings lines")
    if payslip.gross <= 0:
        missing.append("gross wages")
    if payslip.net <= 0:
        missing.append("net wages")

    overtime_earning = any(
        "overtime" in line.label.lower() and line.amount > 0
        for line in payslip.earnings
    )
    if overtime_earning and payslip.overtime_hours <= 0:
        missing.append("overtime hours")

    return missing
