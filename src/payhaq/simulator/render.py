"""Render a structured Payslip as text (and later PDF)."""

from __future__ import annotations

from ..formatting import format_inr
from ..schema import Payslip


def _month_label(pay_month: str) -> str:
    try:
        year, month = pay_month.split("-")
        import calendar

        return f"{calendar.month_name[int(month)]} {year}"
    except (ValueError, IndexError):
        return pay_month


def render_text(payslip: Payslip) -> str:
    lines: list[str] = []
    lines.append(f"PAYSLIP — {_month_label(payslip.pay_month)}")
    lines.append("=" * 62)
    lines.append(f"Employer: {payslip.employer.name}")
    lines.append(f"Address:  {payslip.employer.address}")
    lines.append(f"Employee: {payslip.employee.name} ({payslip.employee.employee_id})")
    lines.append(f"Designation: {payslip.employee.designation}")
    lines.append(f"UAN: {payslip.employee.uan} | Bank A/c: {payslip.employee.bank_account_masked}")
    lines.append(
        f"Paid days: {payslip.paid_days}/{payslip.days_in_month} | "
        f"LOP: {payslip.lop_days} | Overtime hours: {payslip.overtime_hours:g}"
    )
    lines.append("")
    lines.append("EARNINGS")
    lines.append("-" * 62)
    for line in payslip.earnings:
        lines.append(f"{line.label:<38}{format_inr(line.amount):>24}")
    lines.append(f"{'Gross Earnings':<38}{format_inr(payslip.gross):>24}")
    lines.append("")
    lines.append("DEDUCTIONS")
    lines.append("-" * 62)
    for line in payslip.deductions:
        lines.append(f"{line.label:<38}{format_inr(line.amount):>24}")
    total_deductions = sum(line.amount for line in payslip.deductions)
    lines.append(f"{'Total Deductions':<38}{format_inr(total_deductions):>24}")
    lines.append("")
    lines.append(f"{'NET PAY':<38}{format_inr(payslip.net):>24}")
    lines.append("")
    lines.append("EMPLOYER CONTRIBUTIONS (not deducted from employee)")
    lines.append("-" * 62)
    for line in payslip.employer_contributions:
        lines.append(f"{line.label:<38}{format_inr(line.amount):>24}")
    return "\n".join(lines)


def render_compact(payslip: Payslip) -> str:
    """A deliberately different layout for out-of-generator testing."""

    total_deductions = sum(line.amount for line in payslip.deductions)
    earnings = "; ".join(f"{line.label}={line.amount:.2f}" for line in payslip.earnings)
    deductions = "; ".join(f"{line.label}={line.amount:.2f}" for line in payslip.deductions)
    return (
        f"{payslip.employee.name}|{payslip.employee.employee_id}|"
        f"{payslip.pay_month}|paid={payslip.paid_days}/{payslip.days_in_month}|"
        f"UAN={payslip.employee.uan}|bank={payslip.employee.bank_account_masked}\n"
        f"earnings: {earnings}\n"
        f"deductions: {deductions}\n"
        f"gross={payslip.gross:.2f}|deductions_total={total_deductions:.2f}|net={payslip.net:.2f}"
    )
