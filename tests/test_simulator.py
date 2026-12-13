from payhaq.formatting import format_inr
from payhaq.rules.audit import audit_payslip
from payhaq.schema import Line
from payhaq.simulator.errors import inject_overtime_not_double, inject_pf_wrong_base
from payhaq.simulator.payroll import build_payslip
from payhaq.simulator.profiles import Profile


def profile() -> Profile:
    return Profile(
        name="Ravi Kumar",
        employee_id="EMP-1042",
        designation="Software Engineer",
        department="Engineering",
        basic=30_000.0,
        da=3_000.0,
        hra=12_000.0,
        special_allowance=8_000.0,
        conveyance=1_600.0,
        overtime_hours=8.0,
        days_in_month=30,
        paid_days=30,
        lop_days=0,
        zone="Zone 1",
        skill_category="Skilled",
        tds=2_000.0,
        loan=0.0,
        month=11,
        year=2026,
    )


def test_clean_payslip_is_clean():
    payslip = build_payslip(profile())
    audit = audit_payslip(payslip)
    assert audit.clean, [f.error_type for f in audit.findings]
    assert audit.total_underpayment == 0


def test_pf_error_is_detected():
    payslip = build_payslip(profile())
    broken, _ = inject_pf_wrong_base(payslip)
    audit = audit_payslip(broken)
    types = {f.error_type for f in audit.findings}
    assert "pf_wrong_base" in types
    assert audit.total_underpayment > 0


def test_overtime_error_is_detected():
    payslip = build_payslip(profile())
    broken, _ = inject_overtime_not_double(payslip)
    audit = audit_payslip(broken)
    types = {f.error_type for f in audit.findings}
    assert "overtime_not_double" in types
    assert audit.total_underpayment > 0


def test_other_allowance_does_not_mask_overtime():
    payslip = build_payslip(profile())
    broken, _ = inject_overtime_not_double(payslip)
    broken.earnings.insert(0, Line("Other Allowances", 1_000.0, "earning"))
    audit = audit_payslip(broken)
    assert "overtime_not_double" in {f.error_type for f in audit.findings}


def test_ot_label_is_detected():
    payslip = build_payslip(profile())
    broken, _ = inject_overtime_not_double(payslip)
    for line in broken.earnings:
        if "overtime" in line.label.lower():
            line.label = "OT Pay"
    audit = audit_payslip(broken)
    assert "overtime_not_double" in {f.error_type for f in audit.findings}


def test_overtime_error_does_not_create_secondary_esi_error():
    low_wage = Profile(
        name="Meena",
        employee_id="EMP-2001",
        designation="Sales Associate",
        department="Retail",
        basic=11_000.0,
        da=0.0,
        hra=4_400.0,
        special_allowance=3_000.0,
        conveyance=1_600.0,
        overtime_hours=8.0,
        days_in_month=30,
        paid_days=30,
        lop_days=0,
        zone="Zone 3",
        skill_category="Unskilled",
        tds=0.0,
        loan=0.0,
        month=11,
        year=2026,
    )
    payslip = build_payslip(low_wage)
    broken, _ = inject_overtime_not_double(payslip)
    audit = audit_payslip(broken)
    types = {f.error_type for f in audit.findings}
    assert types == {"overtime_not_double"}, types


def test_indian_formatting():
    assert format_inr(123456.78) == "₹1,23,456.78"
