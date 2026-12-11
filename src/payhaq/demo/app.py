"""PayHaq Gradio demo.

This is the rule-engine baseline. The fine-tuned model will replace the
extraction step; the audit engine and the UI stay the same.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..formatting import format_inr
from ..rules.audit import audit_payslip
from ..schema import Payslip

try:  # Gradio is an optional extra.
    import gradio as gr
except ImportError:  # pragma: no cover
    gr = None

ROOT = Path(__file__).resolve().parents[3]
SAMPLES = ROOT / "samples"
SAMPLE_NAMES = [
    "clean_payslip.json",
    "pf_error_payslip.json",
    "overtime_error_payslip.json",
]


def build_letter(payslip: Payslip, audit) -> str:
    if audit.clean:
        return (
            "No correction is needed on this payslip based on the checked rules.\n\n"
            "Keep this audit with your records."
        )
    lines = [
        "Dear HR / Payroll Team,",
        "",
        (
            f"I am writing about my payslip for {payslip.pay_month}. "
            "I found the following:"
        ),
        "",
    ]
    for finding in audit.findings:
        lines.append(
            f"- {finding.error_type}: {format_inr(finding.delta)} — {finding.evidence}"
        )
    lines += [
        "",
        f"Total amount I believe is owed: {format_inr(audit.total_underpayment)}.",
        "",
        "Please review and correct the payslip. I am happy to share the calculation.",
        "",
        "Regards,",
        payslip.employee.name,
    ]
    return "\n".join(lines)


def run(sample_name: str):
    path = SAMPLES / sample_name
    data = json.loads(path.read_text(encoding="utf-8"))
    payslip = Payslip.from_dict(data)
    audit = audit_payslip(payslip)
    rows = [
        [
            f.error_type,
            format_inr(f.expected),
            format_inr(f.actual),
            format_inr(f.delta),
            f.rule,
            f.evidence,
        ]
        for f in audit.findings
    ]
    return (
        audit.summary,
        format_inr(audit.total_underpayment),
        rows,
        build_letter(payslip, audit),
        json.dumps(audit.to_dict(), ensure_ascii=False, indent=2),
    )


def main() -> None:
    if gr is None:
        raise SystemExit(
            "Gradio is not installed. Run: pip install -e '.[demo]' "
            "and then `python -m payhaq.demo.app`."
        )

    with gr.Blocks(title="PayHaq — Your payslip owes you") as demo:
        gr.Markdown(
            "# PayHaq\n"
            "**Your payslip owes you.** Pick a sample payslip and audit it against "
            "the Karnataka-first rule pack. This is an audit, not legal advice."
        )
        sample = gr.Dropdown(
            choices=SAMPLE_NAMES,
            value="pf_error_payslip.json",
            label="Sample payslip",
        )
        button = gr.Button("Audit payslip", variant="primary")
        summary = gr.Markdown()
        total = gr.Textbox(label="Total owed", interactive=False)
        table = gr.Dataframe(
            headers=["Finding", "Expected", "Actual", "Owed", "Rule", "Evidence"],
            label="Findings",
            wrap=True,
        )
        letter = gr.Textbox(label="Ask-HR letter", lines=10)
        raw = gr.Textbox(label="Audit JSON", lines=12)

        outputs = [summary, total, table, letter, raw]
        button.click(run, inputs=sample, outputs=outputs)
        demo.load(run, inputs=sample, outputs=outputs)

    demo.launch()


if __name__ == "__main__":
    main()
