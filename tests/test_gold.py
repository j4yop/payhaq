import pytest
from gold_cases import build_cases

from payhaq.rules.audit import audit_payslip


@pytest.mark.parametrize("case", build_cases(), ids=lambda case: case.name)
def test_gold_case(case):
    audit = audit_payslip(case.payslip)
    found = {finding.error_type for finding in audit.findings}
    assert found == case.expected_types, (
        f"{case.name}: expected {case.expected_types}, got {found}; "
        f"{[f.to_dict() for f in audit.findings]}"
    )
    assert audit.total_underpayment == pytest.approx(case.expected_total, abs=0.01)
    assert audit.clean is (not case.expected_types)
