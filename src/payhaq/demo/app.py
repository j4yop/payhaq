"""PayHaq Gradio demo.

The current demo uses the deterministic rule engine as the extraction/audit
baseline. The fine-tuned model will replace the extraction step; the audit
engine, evidence pack, and UI stay the same.
"""

from __future__ import annotations

import html
import json
import os
from pathlib import Path

from ..baseline.parser import ParseError, parse_payslip_text
from ..formatting import format_inr
from ..rules.audit import audit_payslip
from ..schema import Payslip
from .evidence import write_evidence_pack
from .localize import build_letter
from .localize import summary as localized_summary
from .redact import redact_employee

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


def _load_sample(name: str) -> Payslip:
    path = SAMPLES / name
    return Payslip.from_dict(json.loads(path.read_text(encoding="utf-8")))


def run(sample_name: str | None, pasted_text: str, language: str):
    try:
        if pasted_text and pasted_text.strip():
            payslip = parse_payslip_text(pasted_text)
        else:
            payslip = _load_sample(sample_name or SAMPLE_NAMES[0])
    except (ParseError, ValueError, OSError) as exc:
        return (
            (
                f"Could not read this payslip: {exc}. Use a standard or independent "
                "layout, or pick one of the samples."
            ),
            "—",
            [],
            "",
            None,
            "{}",
        )

    audit = audit_payslip(payslip)
    employee = redact_employee(payslip.employee)
    rows = [
        [
            finding.error_type,
            format_inr(finding.expected),
            format_inr(finding.actual),
            format_inr(finding.delta),
            finding.rule,
            finding.evidence,
        ]
        for finding in audit.findings
    ]
    evidence_path = write_evidence_pack(payslip, audit, language=language)
    header = (
        f"**Employee:** {employee['name']} ({employee['employee_id']})  \n"
        f"**UAN:** {employee['uan']}  \n"
        f"**Bank A/c:** {employee['bank_account_masked']}  \n"
        f"**Pay period:** {payslip.pay_month}"
    )
    summary = f"{header}\n\n{localized_summary(audit, language=language)}"
    return (
        summary,
        format_inr(audit.total_underpayment),
        rows,
        build_letter(payslip, audit, language=language),
        str(evidence_path),
        json.dumps(audit.to_dict(), ensure_ascii=False, indent=2),
    )


def render_findings(rows: list[list[str]]) -> str:
    """Render findings as a compact, wrapping HTML table for the demo."""

    if not rows:
        return "<p><em>No findings. This payslip matches the checks in the rule pack.</em></p>"
    head = (
        '<div style="overflow-x:auto">'
        '<table style="width:100%;border-collapse:collapse;font-size:0.92rem">'
        '<thead><tr style="text-align:left;border-bottom:2px solid #e5e7eb">'
        '<th style="padding:8px 10px">Finding</th>'
        '<th style="padding:8px 10px;white-space:nowrap">Expected</th>'
        '<th style="padding:8px 10px;white-space:nowrap">Actual</th>'
        '<th style="padding:8px 10px;white-space:nowrap">Owed</th>'
        '<th style="padding:8px 10px;min-width:220px">Rule</th>'
        '<th style="padding:8px 10px;min-width:260px">Evidence</th>'
        "</tr></thead><tbody>"
    )
    body = "".join(
        "<tr>"
        f'<td style="padding:8px 10px;white-space:nowrap;font-family:monospace">{html.escape(row[0])}</td>'
        f'<td style="padding:8px 10px;white-space:nowrap">{html.escape(row[1])}</td>'
        f'<td style="padding:8px 10px;white-space:nowrap">{html.escape(row[2])}</td>'
        f'<td style="padding:8px 10px;white-space:nowrap;font-weight:600">{html.escape(row[3])}</td>'
        f'<td style="padding:8px 10px">{html.escape(row[4])}</td>'
        f'<td style="padding:8px 10px">{html.escape(row[5])}</td>'
        "</tr>"
        for row in rows
    )
    return head + body + "</tbody></table></div>"


def run_ui(sample_name: str | None, pasted_text: str, language: str):
    """Run the audit and adapt the findings table for the Markdown component."""

    result = list(run(sample_name, pasted_text, language))
    result[2] = render_findings(result[2])
    return tuple(result)


def main() -> None:
    if gr is None:
        raise SystemExit(
            "Gradio is not installed. Run: pip install -e '.[demo]' "
            "and then `python -m payhaq.demo.app`."
        )

    with gr.Blocks(title="PayHaq — Your payslip owes you") as demo:
        gr.Markdown(
            "# PayHaq\n"
            "**Your payslip owes you.** Paste a payslip or pick a sample, then "
            "audit it against the Karnataka-first rule pack. This is the "
            "rule-engine baseline; the fine-tuned model will replace extraction. "
            "**Use synthetic samples only — do not paste real PII.** "
            "This is an audit, not legal advice."
        )
        with gr.Row():
            sample = gr.Dropdown(
                choices=SAMPLE_NAMES,
                value="pf_error_payslip.json",
                label="Sample payslip",
            )
            language = gr.Radio(
                choices=["English", "हिंदी"],
                value="English",
                label="Summary / letter language",
            )
        pasted = gr.Textbox(
            label="Or paste a payslip (optional)",
            lines=8,
            placeholder="Paste a standard or independent payslip text here...",
        )
        button = gr.Button("Audit payslip", variant="primary")
        summary = gr.Markdown()
        total = gr.Textbox(label="Total owed", interactive=False)
        gr.Markdown("### Findings")
        table = gr.HTML()
        letter = gr.Textbox(label="Ask-HR letter", lines=10)
        evidence = gr.File(label="Download evidence pack")
        raw = gr.Textbox(label="Audit JSON", lines=12)

        outputs = [summary, total, table, letter, evidence, raw]
        button.click(run_ui, inputs=[sample, pasted, language], outputs=outputs)
        demo.load(run_ui, inputs=[sample, pasted, language], outputs=outputs)

    demo.launch(
        server_name=os.environ.get("PAYHAQ_HOST", "127.0.0.1"),
        server_port=int(os.environ.get("PAYHAQ_PORT", "7860")),
        share=os.environ.get("PAYHAQ_SHARE", "0") == "1",
    )


if __name__ == "__main__":
    main()
