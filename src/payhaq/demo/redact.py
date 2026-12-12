"""PII redaction for the PayHaq demo and evidence pack."""

from __future__ import annotations

from ..schema import Employee, Payslip


def mask_value(value: str, keep: int = 4) -> str:
    if not value:
        return ""
    if len(value) <= keep:
        return "*" * len(value)
    return "*" * (len(value) - keep) + value[-keep:]


def redact_name(name: str) -> str:
    parts = name.split()
    if not parts:
        return "***"
    if len(parts) == 1:
        return parts[0][:1] + "***"
    return f"{parts[0]} {parts[-1][:1]}***"


def redact_employee(employee: Employee) -> dict[str, str]:
    return {
        "name": redact_name(employee.name),
        "employee_id": employee.employee_id,
        "uan": mask_value(employee.uan),
        "bank_account_masked": mask_value(employee.bank_account_masked),
        "designation": employee.designation,
    }


def redact_payslip(payslip: Payslip) -> dict:
    return {
        "employee": redact_employee(payslip.employee),
        "employer": payslip.employer.name,
        "pay_month": payslip.pay_month,
        "paid_days": payslip.paid_days,
        "days_in_month": payslip.days_in_month,
        "gross": payslip.gross,
        "net": payslip.net,
    }
