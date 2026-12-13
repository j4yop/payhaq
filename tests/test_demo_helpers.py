import json
from pathlib import Path

from payhaq.demo.app import render_findings, run, run_ui
from payhaq.demo.evidence import build_evidence_pack
from payhaq.demo.localize import summary as localized_summary
from payhaq.demo.redact import mask_value, redact_employee, redact_name
from payhaq.rules.audit import audit_payslip
from payhaq.schema import Payslip
from payhaq.simulator.render import render_text

ROOT = Path(__file__).resolve().parents[1]


def sample(name: str) -> Payslip:
    return Payslip.from_dict(json.loads((ROOT / "samples" / name).read_text()))


def test_redaction():
    assert mask_value("100000000000").endswith("0000")
    assert mask_value("100000000000").startswith("*")
    assert redact_name("Ravi Kumar") == "Ravi K***"
    employee = redact_employee(sample("clean_payslip.json").employee)
    assert employee["uan"].startswith("*")


def test_hindi_summary():
    payslip = sample("pf_error_payslip.json")
    audit = audit_payslip(payslip)
    text = localized_summary(audit, language="हिंदी")
    assert "समस्या" in text or "कोई" in text


def test_evidence_pack():
    payslip = sample("pf_error_payslip.json")
    audit = audit_payslip(payslip)
    text = build_evidence_pack(payslip, audit)
    assert "Audit Evidence Pack" in text
    assert "pf_wrong_base" in text
    assert "not legal advice" in text


def test_run_with_sample():
    summary, total, rows, letter, evidence, raw, tax = run(
        "pf_error_payslip.json", "", "English"
    )
    assert "finding" in summary.lower()
    assert total != "₹0.00"
    assert rows
    assert "Dear HR" in letter
    assert "Ravi Kumar" not in letter
    assert evidence and Path(evidence).exists()
    assert "pf_wrong_base" in raw
    assert "Tax-break leads" in tax
    assert "80C" in tax
    assert "₹3,000.00" in tax


def test_run_with_pasted_text():
    payslip = sample("pf_error_payslip.json")
    _summary, total, rows, _letter, evidence, _raw, tax = run(
        None, render_text(payslip), "English"
    )
    assert rows
    assert total != "₹0.00"
    assert evidence and Path(evidence).exists()
    assert "Tax-break leads" in tax


def test_run_with_garbage():
    summary, _total, rows, _letter, evidence, _raw, tax = run(None, "not a payslip", "English")
    assert "Could not read" in summary
    assert rows == []
    assert evidence is None
    assert tax == ""


def test_render_findings():
    assert "No findings" in render_findings([])
    table = render_findings(
        [["pf_wrong_base", "₹3,000.00", "₹6,816.00", "₹3,816.00", "PF rule", "a | b"]]
    )
    assert "<table" in table
    assert "pf_wrong_base" in table
    assert "a | b" in table
    assert "<script>" not in render_findings(
        [["x", "1", "2", "3", "<script>alert(1)</script>", "safe"]]
    )


def test_run_ui_order():
    summary, total, table, tax, letter, evidence, raw = run_ui(
        "pf_error_payslip.json", "", "English"
    )
    assert "finding" in summary.lower()
    assert "₹3,816.00" in total
    assert "ph-total" in total
    assert "<table" in table
    assert "Tax-break leads" in tax
    assert "Dear HR" in letter
    assert evidence and Path(evidence).exists()
    assert "pf_wrong_base" in raw
