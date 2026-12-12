import pytest
from gold_cases import base_profile

from payhaq.baseline.parser import ParseError, parse_payslip_text
from payhaq.simulator.independent import render_independent
from payhaq.simulator.noisy import render_noisy
from payhaq.simulator.payroll import build_payslip
from payhaq.simulator.render import render_text


def wrapped(body: str) -> str:
    return f"SYSTEM\n\nPAYSLIP\n-------\n{body}\n\nAUDIT JSON\n----------"


def test_standard_roundtrip():
    payslip = build_payslip(base_profile())
    parsed = parse_payslip_text(wrapped(render_text(payslip)))
    assert parsed.basic == payslip.basic
    assert parsed.gross == payslip.gross
    assert parsed.net == payslip.net
    assert parsed.overtime_hours == payslip.overtime_hours


def test_independent_roundtrip():
    payslip = build_payslip(base_profile())
    parsed = parse_payslip_text(wrapped(render_independent(payslip)))
    assert parsed.basic == payslip.basic
    assert parsed.gross == payslip.gross
    assert parsed.net == payslip.net


def test_noisy_layout_fails_cleanly():
    payslip = build_payslip(base_profile())
    with pytest.raises(ParseError):
        parse_payslip_text(wrapped(render_noisy(payslip, variant="test")))
