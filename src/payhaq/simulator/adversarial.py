"""A separate adversarial renderer, never used in training.

This is intentionally a different module from ``noisy.py``: different
labels, different section names, a totals-first layout, and a different
amount format. It exists only for the out-of-generator test, so the model
cannot learn this exact renderer during training.
"""

from __future__ import annotations

from ..schema import Payslip

LABELS = {
    "Basic Salary": "BASIC",
    "Dearness Allowance": "DA",
    "House Rent Allowance": "HRA",
    "Special Allowance": "OTHER",
    "Conveyance": "TRAVEL",
    "Overtime": "O/T",
    "Provident Fund (Employee)": "P.F.",
    "ESI (Employee)": "E.S.I.",
    "Professional Tax": "P.TAX",
    "TDS": "T.D.S.",
    "Loan / Advance": "ADV.",
}


def _amt(amount: float) -> str:
    return f"{amount:,.2f}"


def render_adversarial(payslip: Payslip) -> str:
    earnings = [
        f"{LABELS.get(line.label, line.label)} {_amt(line.amount)}"
        for line in payslip.earnings
        if line.amount > 0
    ]
    deductions = [
        f"{LABELS.get(line.label, line.label)} {_amt(line.amount)}"
        for line in payslip.deductions
        if line.amount > 0
    ]
    # Totals first, then employee details, then the table. No EARNINGS or
    # DEDUCTIONS markers: a parser cannot rely on section headings.
    return "\n".join(
        [
            "PAY STATEMENT / ADVISORY",
            f"Month {payslip.pay_month}",
            f"GROSS {_amt(payslip.gross)}",
            f"NET {_amt(payslip.net)}",
            f"NAME {payslip.employee.name}",
            f"CODE {payslip.employee.employee_id}",
            f"UAN {payslip.employee.uan}",
            f"ACCT {payslip.employee.bank_account_masked}",
            f"PAID {payslip.paid_days}/{payslip.days_in_month}",
            f"OT_HRS {payslip.overtime_hours:g}",
            "",
            "CREDITS",
            *earnings,
            "",
            "DEBITS",
            *deductions,
        ]
    )
