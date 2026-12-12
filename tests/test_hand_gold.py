"""Hand-computed spot checks, independent of the simulator.

These Payslip objects are written by hand with explicit arithmetic, so they
do not depend on build_payslip() or the injectors. They are intentionally
small; the 20-case gold suite covers breadth.
"""

import pytest

from payhaq.rules.audit import audit_payslip
from payhaq.schema import Employee, Employer, Line, Payslip


def payslip(
    *,
    basic: float = 20_000.0,
    da: float = 0.0,
    earnings_extra: list[Line] | None = None,
    deductions: list[Line] | None = None,
    gross: float = 31_600.0,
    net: float = 29_000.0,
    overtime_hours: float = 0.0,
) -> Payslip:
    return Payslip(
        employee=Employee(
            name="Hand Check",
            employee_id="EMP-9001",
            uan="100000000000",
            bank_account_masked="XXXXXX9001",
        ),
        employer=Employer(),
        pay_month="2026-11",
        pay_date="2026-11-30",
        days_in_month=30,
        paid_days=30,
        lop_days=0,
        earnings=[
            Line("Basic Salary", basic),
            Line("Dearness Allowance", da),
            Line("House Rent Allowance", 8_000.0),
            Line("Special Allowance", 2_000.0),
            Line("Conveyance", 1_600.0),
            *(earnings_extra or []),
        ],
        deductions=deductions
        or [
            Line("Provident Fund (Employee)", 2_400.0, "deduction"),
            Line("ESI (Employee)", 0.0, "deduction"),
            Line("Professional Tax", 200.0, "deduction"),
            Line("TDS", 0.0, "deduction"),
            Line("Loan / Advance", 0.0, "deduction"),
        ],
        gross=gross,
        net=net,
        overtime_hours=overtime_hours,
        basic=basic,
        da=da,
        scheduled_employment="Unknown",
    )


def test_hand_clean():
    audit = audit_payslip(payslip())
    assert audit.clean
    assert audit.total_underpayment == 0


def test_hand_pf_error():
    audit = audit_payslip(
        payslip(
            deductions=[
                Line("Provident Fund (Employee)", 3_792.0, "deduction"),
                Line("ESI (Employee)", 0.0, "deduction"),
                Line("Professional Tax", 200.0, "deduction"),
                Line("TDS", 0.0, "deduction"),
                Line("Loan / Advance", 0.0, "deduction"),
            ],
            net=27_608.0,
        )
    )
    assert {f.error_type for f in audit.findings} == {"pf_wrong_base"}
    assert audit.total_underpayment == pytest.approx(1_392.0, abs=0.01)


def test_hand_overtime_error():
    audit = audit_payslip(
        payslip(
            earnings_extra=[Line("Overtime", 833.33)],
            gross=32_433.33,
            net=29_833.33,
            overtime_hours=10.0,
        )
    )
    assert {f.error_type for f in audit.findings} == {"overtime_not_double"}
    assert audit.total_underpayment == pytest.approx(833.34, abs=0.02)


def test_hand_pt_error():
    audit = audit_payslip(
        payslip(
            deductions=[
                Line("Provident Fund (Employee)", 2_400.0, "deduction"),
                Line("ESI (Employee)", 0.0, "deduction"),
                Line("Professional Tax", 300.0, "deduction"),
                Line("TDS", 0.0, "deduction"),
                Line("Loan / Advance", 0.0, "deduction"),
            ],
            net=28_900.0,
        )
    )
    assert {f.error_type for f in audit.findings} == {"professional_tax_wrong"}
    assert audit.total_underpayment == pytest.approx(100.0, abs=0.01)


def test_hand_esi_error():
    audit = audit_payslip(
        payslip(
            deductions=[
                Line("Provident Fund (Employee)", 2_400.0, "deduction"),
                Line("ESI (Employee)", 237.0, "deduction"),
                Line("Professional Tax", 200.0, "deduction"),
                Line("TDS", 0.0, "deduction"),
                Line("Loan / Advance", 0.0, "deduction"),
            ],
            net=28_763.0,
        )
    )
    assert {f.error_type for f in audit.findings} == {"esi_wrongly_deducted"}
    assert audit.total_underpayment == pytest.approx(237.0, abs=0.01)
