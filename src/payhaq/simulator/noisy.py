"""A noisy, adversarial payslip renderer.

The clean templates are easy for a regex parser. Real payslips are not:
labels differ, field order changes, amounts use different symbols, and
layout is inconsistent. This renderer creates two variants:

- ``train``: noisy but seen during training.
- ``test``: a different synonym set and amount format, held out.

The structured gold record is unchanged; only the prompt text differs.
"""

from __future__ import annotations

import random

from ..schema import Payslip

TRAIN_LABELS = {
    "Basic Salary": "Basic Pay",
    "Dearness Allowance": "DA",
    "House Rent Allowance": "HRA",
    "Special Allowance": "Special Allow.",
    "Conveyance": "Conveyance",
    "Overtime": "OT Pay",
    "Provident Fund (Employee)": "PF Contribution",
    "ESI (Employee)": "ESI Contribution",
    "Professional Tax": "Prof. Tax",
    "TDS": "Income Tax",
    "Loan / Advance": "Loan",
}

TEST_LABELS = {
    "Basic Salary": "Basic",
    "Dearness Allowance": "Dearness Allow.",
    "House Rent Allowance": "House Rent",
    "Special Allowance": "Other Allow.",
    "Conveyance": "Travel Allow.",
    "Overtime": "Overtime Wages",
    "Provident Fund (Employee)": "Provident Fund",
    "ESI (Employee)": "ESIC",
    "Professional Tax": "P-Tax",
    "TDS": "TDS",
    "Loan / Advance": "Advance",
}


def _fmt(amount: float, variant: str) -> str:
    if variant == "train":
        return f"Rs. {amount:,.2f}"
    # Held-out format: no symbol, Indian-style grouping is deliberately
    # inconsistent, and some values are rounded to whole rupees.
    if amount == int(amount):
        return f"{int(amount):,}"
    return f"{amount:,.2f}"


def render_noisy(payslip: Payslip, variant: str = "train") -> str:
    if variant not in {"train", "test"}:
        raise ValueError(f"unknown noisy variant: {variant!r}")
    labels = TRAIN_LABELS if variant == "train" else TEST_LABELS
    seed = sum(ord(ch) for ch in payslip.employee.employee_id + payslip.pay_month)
    rng = random.Random(seed)

    header = rng.choice(["SALARY SLIP", "PAY ADVICE", "WAGE SLIP", "PAY STATEMENT"])
    earnings = [
        f"{labels.get(line.label, line.label)}: {_fmt(line.amount, variant)}"
        for line in payslip.earnings
        if line.amount > 0
    ]
    deductions = [
        f"{labels.get(line.label, line.label)}: {_fmt(line.amount, variant)}"
        for line in payslip.deductions
        if line.amount > 0
    ]
    rng.shuffle(earnings)
    rng.shuffle(deductions)

    lines = [
        header,
        f"Period: {payslip.pay_month}",
        f"Name: {payslip.employee.name}",
        f"Emp ID: {payslip.employee.employee_id}",
        f"UAN: {payslip.employee.uan}",
        f"A/c: {payslip.employee.bank_account_masked}",
        f"Paid Days: {payslip.paid_days} of {payslip.days_in_month}",
        f"OT Hours: {payslip.overtime_hours:g}",
        "",
        "EARNINGS",
        *earnings,
        "",
        "DEDUCTIONS",
        *deductions,
        "",
        f"Gross: {_fmt(payslip.gross, variant)}",
        f"Net: {_fmt(payslip.net, variant)}",
    ]
    # Random blank lines and indentation make the text less regular.
    out: list[str] = []
    for line in lines:
        out.append((" " * rng.choice([0, 0, 1, 2])) + line)
        if rng.random() < 0.15:
            out.append("")
    return "\n".join(out)
