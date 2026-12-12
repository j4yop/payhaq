"""An independent payslip renderer for out-of-generator testing.

The standard renderer is a human-readable payslip. This renderer is a
different layout, field order, label vocabulary, and number format. It is
still generated from the same structured record, so it tests layout and
label generalization rather than a different payroll engine. That limitation
is disclosed in the data card.
"""

from __future__ import annotations

from ..schema import Payslip

ABBREVIATIONS = {
    "basic salary": "BASIC",
    "dearness allowance": "DA",
    "house rent allowance": "HRA",
    "special allowance": "SPECIAL",
    "conveyance": "CONVEYANCE",
    "overtime": "OT",
    "provident fund (employee)": "PF",
    "provident fund": "PF",
    "esi (employee)": "ESI",
    "esi": "ESI",
    "professional tax": "PT",
    "tds": "TDS",
    "loan / advance": "LOAN",
}


def _abbrev(label: str) -> str:
    return ABBREVIATIONS.get(label.lower(), label.upper().replace(" ", "_"))


def render_independent(payslip: Payslip) -> str:
    earnings = "|".join(f"{_abbrev(line.label)}={line.amount:.2f}" for line in payslip.earnings)
    deductions = "|".join(
        f"{_abbrev(line.label)}={line.amount:.2f}" for line in payslip.deductions
    )
    return (
        f"PAYSLIP|{payslip.pay_month}\n"
        f"EMPLOYER|{payslip.employer.name}|{payslip.employer.address}\n"
        f"EMPLOYEE|{payslip.employee.name}|{payslip.employee.employee_id}"
        f"|UAN={payslip.employee.uan}|BANK={payslip.employee.bank_account_masked}\n"
        f"ATTENDANCE|paid={payslip.paid_days}|days={payslip.days_in_month}"
        f"|LOP={payslip.lop_days}|OT_HOURS={payslip.overtime_hours:g}\n"
        f"EARNINGS|{earnings}\n"
        f"DEDUCTIONS|{deductions}\n"
        f"TOTALS|GROSS={payslip.gross:.2f}|NET={payslip.net:.2f}"
    )
