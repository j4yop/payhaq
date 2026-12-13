"""PayHaq Gradio demo.

The default path uses the deterministic regex extractor and rule engine. A
local "Tuned Qwen3.5-4B (slow)" option appears when the 4-bit base and PEFT
adapter are present; the audit engine, evidence pack, and UI are shared.
"""

from __future__ import annotations

import html
import json
import os
from pathlib import Path

from ..baseline.parser import ParseError, parse_payslip_text
from ..formatting import format_inr
from ..rules.audit import audit_payslip
from ..rules.pf import employee_pf
from ..schema import Payslip, line_amount
from ..simulator.generate import SYSTEM_PROMPT
from ..simulator.render import render_text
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


def tuned_available() -> bool:
    try:
        from .tuned import available

        return available()
    except Exception:  # noqa: BLE001 - MLX is optional
        return False


def run(
    sample_name: str | None,
    pasted_text: str,
    language: str,
    extractor: str = "Rules (fast)",
):
    warning = ""
    use_tuned = extractor.startswith("Tuned")
    try:
        if use_tuned:
            from .tuned import get_extractor

            if pasted_text and pasted_text.strip():
                body = pasted_text
            else:
                body = render_text(_load_sample(sample_name or SAMPLE_NAMES[0]))
            # The adapter was trained on this exact instruction prefix.
            prompt = f"{SYSTEM_PROMPT}\n\nPAYSLIP\n-------\n{body}\n\nPAYSLIP JSON\n-----------"
            payslip = get_extractor().extract(prompt)
        elif pasted_text and pasted_text.strip():
            payslip = parse_payslip_text(pasted_text)
        else:
            payslip = _load_sample(sample_name or SAMPLE_NAMES[0])
    except Exception as exc:  # noqa: BLE001 - fall back to the parser
        if not use_tuned:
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
                "",
            )
        warning = (
            f"Tuned extraction failed ({type(exc).__name__}: {exc}); "
            "fell back to the rule-engine parser.\n\n"
        )
        try:
            if pasted_text and pasted_text.strip():
                payslip = parse_payslip_text(pasted_text)
            else:
                payslip = _load_sample(sample_name or SAMPLE_NAMES[0])
        except (ParseError, ValueError, OSError) as fallback_exc:
            return (
                (
                    f"Could not read this payslip: {fallback_exc}. Use a standard "
                    "or independent layout, or pick one of the samples."
                ),
                "—",
                [],
                "",
                None,
                "{}",
                "",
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
    summary = f"{warning}{header}\n\n{localized_summary(audit, language=language)}"
    return (
        summary,
        format_inr(audit.total_underpayment),
        rows,
        build_letter(payslip, audit, language=language),
        str(evidence_path),
        json.dumps(audit.to_dict(), ensure_ascii=False, indent=2),
        tax_leads(payslip),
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


def tax_leads(payslip: Payslip) -> str:
    """Deterministic, payslip-level tax leads. Not a tax computation."""

    leads: list[str] = []
    pf = employee_pf(
        payslip.basic,
        payslip.da,
        consent=payslip.pf_consent_for_higher_wages,
    )
    if pf > 0:
        leads.append(
            f"Employee PF of {format_inr(pf)} is eligible under Section 80C "
            "if you file under the old regime."
        )
    tds = line_amount(payslip.deductions, "tds", "income tax")
    if tds > 0:
        leads.append(
            f"TDS of {format_inr(tds)} was deducted. Reconcile it with Form "
            "26AS/AIS before filing; a payslip alone cannot confirm the credit."
        )
    if not any("nps" in line.label.lower() for line in payslip.deductions):
        leads.append(
            "No NPS line is visible. 80CCD(1B) needs a separate contribution; "
            "a payslip cannot confirm whether you made one."
        )
    if not leads:
        leads.append("No PF, TDS, or NPS line was found on this payslip.")
    body = "\n".join(f"- {lead}" for lead in leads)
    return f"### Tax-break leads\n{body}\n\n_Leads only, not tax advice._"


def run_ui(
    sample_name: str | None,
    pasted_text: str,
    language: str,
    extractor: str = "Rules (fast)",
):
    """Run the audit and adapt the findings table for the Markdown component."""

    result = list(run(sample_name, pasted_text, language, extractor))
    result[2] = render_findings(result[2])
    # UI order: summary, total, table, tax leads, letter, evidence, raw JSON.
    return (result[0], result[1], result[2], result[6], result[3], result[4], result[5])


def main() -> None:
    if gr is None:
        raise SystemExit(
            "Gradio is not installed. Run: pip install -e '.[demo]' "
            "and then `python -m payhaq.demo.app`."
        )

    with gr.Blocks(title="PayHaq — Your payslip owes you") as demo:
        gr.Markdown(
            "# PayHaq\n"
            "**Your payslip owes you.** Paste a payslip or pick a sample. The "
            "audit checks PF, ESI, professional tax, overtime, and Form V, and "
            "surfaces tax-break leads. "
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
        extractor_choices = ["Rules (fast)"]
        has_tuned = tuned_available()
        if has_tuned:
            extractor_choices.append("Tuned Qwen3.5-4B (slow)")
        extractor = gr.Radio(
            choices=extractor_choices,
            value="Rules (fast)",
            label="Extraction engine",
            info=(
                "Tuned loads a 3 GB model; first run takes ~30–60 s. Rules are instant."
                if has_tuned
                else "Deterministic rules; instant."
            ),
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
        tax = gr.Markdown()
        letter = gr.Textbox(label="Ask-HR letter", lines=10)
        evidence = gr.File(label="Download evidence pack")
        raw = gr.Textbox(label="Audit JSON", lines=12)

        outputs = [summary, total, table, tax, letter, evidence, raw]
        button.click(
            run_ui,
            inputs=[sample, pasted, language, extractor],
            outputs=outputs,
        )
        demo.load(
            run_ui,
            inputs=[sample, pasted, language, extractor],
            outputs=outputs,
        )

    host = (
        os.environ.get("PAYHAQ_HOST")
        or os.environ.get("GRADIO_SERVER_NAME")
        or "127.0.0.1"
    )
    port = int(
        os.environ.get("PAYHAQ_PORT")
        or os.environ.get("GRADIO_SERVER_PORT")
        or os.environ.get("PORT")
        or "7860"
    )
    demo.launch(
        server_name=host,
        server_port=port,
        share=os.environ.get("PAYHAQ_SHARE", "0") == "1",
    )


if __name__ == "__main__":
    main()
