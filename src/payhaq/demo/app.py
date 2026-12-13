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


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Instrument+Serif:ital@0;1&display=swap');

:root {
  --paper: #e8ede4;
  --raised: #f7f9f3;
  --ink: #121814;
  --ink-soft: #37423a;
  --muted: #556157;
  --rule: #c9d2c5;
  --rule-strong: #aab7a8;
  --accent: #ad3a12;
  --accent-wash: #f3d8ca;
  --good: #1c5a43;
  --good-wash: #d9e8df;
  --serif: "Instrument Serif", "Iowan Old Style", Palatino, Georgia, serif;
  --sans: "Atkinson Hyperlegible", "Helvetica Neue", Arial, sans-serif;
}

body, .gradio-container {
  background: var(--paper) !important;
  color: var(--ink) !important;
  font-family: var(--sans) !important;
}
.gradio-container {
  max-width: 1180px !important;
  margin: 0 auto !important;
  padding: 0 24px 30px !important;
}
.gradio-container .prose { color: var(--ink-soft); }
.gradio-container .prose strong { color: var(--ink); }
footer { display: none !important; }
::selection { background: var(--accent-wash); color: var(--ink); }

/* Masthead and hero */
.ph-masthead {
  display: flex; align-items: center; justify-content: space-between; gap: 18px;
  padding: 18px 0; border-bottom: 1px solid var(--rule);
}
.ph-brand {
  display: inline-flex; align-items: baseline; gap: 9px;
  font-weight: 700; letter-spacing: -0.02em; font-size: 18px;
  color: var(--ink) !important; text-decoration: none !important;
}
.ph-seal {
  width: 21px; height: 21px; border: 1.5px solid var(--ink);
  display: inline-grid; place-items: center;
  font-family: var(--serif); font-size: 13px; transform: translateY(2px);
}
.ph-mast-links { display: flex; align-items: center; gap: 18px; font-size: 12.5px; }
.ph-mast-links a { color: var(--muted) !important; text-decoration: none !important; }
.ph-mast-links a:hover { color: var(--ink) !important; }
.ph-live {
  display: inline-flex; align-items: center; gap: 7px;
  color: var(--good); font-size: 11px; letter-spacing: .1em;
  text-transform: uppercase; font-weight: 700;
}
.ph-live i { width: 6px; height: 6px; border-radius: 50%; background: var(--good); }
.ph-hero { padding: 34px 0 24px; }
.ph-hero h1 {
  margin: 0; font-family: var(--serif); font-weight: 400;
  font-size: clamp(2.7rem, 5.2vw, 4.15rem); line-height: .98; letter-spacing: -0.035em;
  max-width: none; color: var(--ink);
}
.ph-hero h1 em { color: var(--accent); font-style: normal; }
.ph-hero p { margin: 13px 0 0; max-width: 56ch; color: var(--ink-soft); font-size: 15px; text-wrap: pretty; }
.ph-hero p strong { color: var(--ink); }

/* Two panels */
.ph-grid { gap: 20px !important; align-items: flex-start !important; }
.ph-panel { align-self: flex-start !important; height: fit-content !important; }
.ph-followup { margin-top: 20px !important; }
.ph-panel {
  background: var(--raised) !important; border: 1px solid var(--rule-strong) !important;
  border-radius: 2px !important; padding: 20px !important;
  box-shadow: 0 18px 42px rgba(18,24,20,.10) !important;
}
.ph-panel-head {
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px;
  border-bottom: 1px solid var(--rule); padding-bottom: 9px; margin-bottom: 14px;
}
.ph-panel-head h2 {
  margin: 0; font-family: var(--serif); font-weight: 400;
  font-size: 21px; letter-spacing: -.02em; color: var(--ink);
}
.ph-panel-head span {
  color: var(--muted); font-size: 11px; letter-spacing: .12em;
  text-transform: uppercase; font-weight: 700;
}

/* Form controls */
.gradio-container label > span, .gradio-container .block-title {
  color: var(--muted) !important; font-size: 11px !important;
  letter-spacing: .1em !important; text-transform: uppercase !important; font-weight: 700 !important;
}
.gradio-container textarea, .gradio-container input[type="text"],
.gradio-container .wrap-inner {
  background: #fffdf8 !important; color: var(--ink) !important;
  border-color: var(--rule-strong) !important; border-radius: 1px !important;
}
.gradio-container textarea::placeholder, .gradio-container input::placeholder {
  color: var(--muted) !important; opacity: 1 !important;
}
.gradio-container textarea:focus, .gradio-container input:focus {
  outline: 2px solid var(--accent) !important; outline-offset: 1px !important;
  box-shadow: none !important;
}
.ph-primary {
  background: var(--ink) !important; color: var(--paper) !important;
  border: 1px solid var(--ink) !important; border-radius: 1px !important;
  font-weight: 600 !important; min-height: 44px !important;
  transition: transform .16s ease, background .16s ease !important;
}
.ph-primary:hover { background: #252b35 !important; transform: translateY(-2px); }
.ph-hint { margin: 10px 0 0; color: var(--muted); font-size: 12.5px; line-height: 1.5; }

/* Summary and total */
.ph-summary { font-size: 13px; color: var(--ink-soft); text-wrap: pretty; }
.ph-summary p { margin: 0 0 8px; }
.ph-summary strong { color: var(--ink); }
.ph-total { margin: 8px 0 16px; }
.ph-total span {
  display: block; color: var(--muted); font-size: 11px; letter-spacing: .12em;
  text-transform: uppercase; font-weight: 700; margin-bottom: 2px;
}
.ph-total strong {
  display: block; font-family: var(--serif); font-weight: 400;
  font-size: clamp(2.7rem, 5vw, 3.8rem); line-height: 1; letter-spacing: -.04em;
  font-variant-numeric: tabular-nums;
}
.ph-h2 h2 {
  font-family: var(--serif) !important; font-weight: 400 !important;
  font-size: 22px !important; letter-spacing: -.02em !important;
  margin: 20px 0 8px !important; color: var(--ink) !important;
}
.ph-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
.ph-table th, .ph-table td {
  text-align: left; padding: 9px 7px; border-bottom: 1px solid var(--rule); vertical-align: top;
}
.ph-table th {
  color: var(--muted); font-size: 11px; letter-spacing: .09em;
  text-transform: uppercase; font-weight: 700;
}
.ph-finding { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; white-space: nowrap; font-size: 12px; }
.ph-num { white-space: nowrap; font-variant-numeric: tabular-nums; }
.ph-owed { white-space: nowrap; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }
.ph-rule { color: var(--ink-soft); }
.ph-evidence { display: block; color: var(--muted); margin-top: 3px; }
.ph-empty { color: var(--muted); font-size: 13px; padding: 8px 0; }

/* Tax leads and letter */
.ph-tax h2 {
  font-family: var(--serif) !important; font-weight: 400 !important;
  font-size: 22px !important; letter-spacing: -.02em !important;
  margin: 24px 0 6px !important; color: var(--ink) !important;
}
.ph-tax ul { margin: 6px 0 0; padding-left: 18px; color: var(--ink-soft); font-size: 13px; }
.ph-tax li { margin: 4px 0; max-width: 66ch; text-wrap: pretty; }
.ph-tax p { color: var(--muted); font-size: 12.5px; text-wrap: pretty; }
.ph-letter textarea { font-size: 13px !important; line-height: 1.5 !important; }

/* Footer */
.ph-footer {
  margin-top: 26px; border-top: 1px solid var(--rule); padding-top: 14px;
  display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  color: var(--muted); font-size: 12px;
}
.ph-footer a { color: var(--muted) !important; text-decoration: none !important; }
.ph-footer a:hover { color: var(--ink) !important; }

.ph-plain, .ph-summary, .ph-h2, .ph-tax {
  background: transparent !important; border: 0 !important;
  box-shadow: none !important; padding: 0 !important;
}
.ph-panel .block, .ph-panel .form {
  background: transparent !important; border: 0 !important;
  box-shadow: none !important;
}
.ph-panel .file { background: #fbfcf8 !important; }
.ph-panel .info, .ph-panel [class*="info"] { color: var(--muted) !important; }
.ph-panel .file a, .ph-panel .file button, .ph-panel .file svg { color: var(--accent) !important; }
.ph-table-wrap { overflow-x: auto; }

@media (max-width: 760px) {
  .gradio-container { width: 100% !important; min-width: 0 !important; max-width: 100% !important; padding: 0 14px 24px !important; overflow-x: clip !important; }
  .gradio-container .main { padding: 12px !important; min-width: 0 !important; }
  .gradio-container .main, .gradio-container .wrap, .gradio-container .contain,
  .ph-grid, .ph-panel, .ph-panel .form, .ph-panel .block, .ph-table-wrap {
    min-width: 0 !important; max-width: 100% !important;
  }
  .ph-grid { flex-direction: column !important; flex-wrap: wrap !important; }
  .ph-grid > *, .ph-panel { width: 100% !important; min-width: 0 !important; }
  .ph-panel { padding: 15px !important; box-shadow: none !important; }
  .ph-table-wrap { overflow: visible !important; }
  .ph-table, .ph-table thead, .ph-table tbody, .ph-table tr, .ph-table td { display: block; width: 100% !important; }
  .ph-table thead { display: none; }
  .ph-table tr { border-bottom: 1px solid var(--rule); padding: 10px 0; }
  .ph-table td { border: 0; padding: 3px 0; white-space: normal !important; }
  .ph-table td::before {
    content: attr(data-label); display: block; color: var(--muted);
    font-size: 11px; letter-spacing: .08em; text-transform: uppercase; font-weight: 700;
  }
  .ph-table td.ph-finding { font-size: 12.5px; padding-top: 0; }
  .ph-table td.ph-finding::before { display: none; }
  .ph-mast-links a { display: inline; }
  .ph-mast-links a:last-child { display: none; }
  .ph-live { display: none; }
  .ph-hero { padding: 24px 0 18px; }
  .ph-hero h1 { font-size: clamp(2.5rem, 11vw, 3.4rem); }
}
"""

HEADER = """
<div class="ph-masthead">
  <a class="ph-brand" href="https://payhaq-web.vercel.app" target="_blank" rel="noreferrer">
    <span class="ph-seal">P</span> PayHaq
  </a>
  <div class="ph-mast-links">
    <span class="ph-live"><i></i> Rules · Karnataka</span>
    <a href="https://payhaq-web.vercel.app" target="_blank" rel="noreferrer">Project page</a>
    <a href="https://github.com/j4yop/payhaq" target="_blank" rel="noreferrer">GitHub</a>
  </div>
</div>
<section class="ph-hero">
  <h1>Audit a payslip.<br /><em>Keep the rupees.</em></h1>
  <p>PF, ESI, professional tax, overtime, and Form V, checked by the same deterministic
  rule engine as the product. <strong>Use synthetic samples only.</strong> This is an audit,
  not legal or tax advice.</p>
</section>
"""

FOOTER = """
<div class="ph-footer">
  <span>PayHaq v0.1.0 · synthetic samples only · no payslip leaves the server</span>
  <span><a href="https://huggingface.co/j4yop/payhaq-audit-4b" target="_blank" rel="noreferrer">Model</a> ·
  <a href="https://github.com/j4yop/payhaq/releases/tag/v0.1.0" target="_blank" rel="noreferrer">Release</a> ·
  <a href="https://github.com/j4yop/payhaq/releases/download/v0.1.0/payhaq-demo.mp4" target="_blank" rel="noreferrer">Demo video</a></span>
</div>
"""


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
    """Render findings as a ruled ledger table for the demo."""

    if not rows:
        return '<p class="ph-empty">No findings. This payslip matches the checks in the rule pack.</p>'
    head = (
        '<div class="ph-table-wrap"><table class="ph-table">'
        "<thead><tr>"
        "<th>Finding</th><th>Expected</th><th>Actual</th><th>Owed</th><th>Rule / evidence</th>"
        "</tr></thead><tbody>"
    )
    body = "".join(
        "<tr>"
        f'<td class="ph-finding" data-label="Finding">{html.escape(row[0])}</td>'
        f'<td class="ph-num" data-label="Expected">{html.escape(row[1])}</td>'
        f'<td class="ph-num" data-label="Actual">{html.escape(row[2])}</td>'
        f'<td class="ph-owed" data-label="Owed">{html.escape(row[3])}</td>'
        f'<td data-label="Rule / evidence"><span class="ph-rule">{html.escape(row[4])}</span>'
        f'<span class="ph-evidence">{html.escape(row[5])}</span></td>'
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
    return f"## Tax-break leads\n{body}\n\n_Leads only, not tax advice._"


def run_ui(
    sample_name: str | None,
    pasted_text: str,
    language: str,
    extractor: str = "Rules (fast)",
):
    """Run the audit and adapt the findings table for the Markdown component."""

    result = list(run(sample_name, pasted_text, language, extractor))
    result[1] = (
        '<div class="ph-total"><span>Total owed</span>'
        f"<strong>{html.escape(result[1])}</strong></div>"
    )
    result[2] = render_findings(result[2])
    # UI order: summary, total, table, tax leads, letter, evidence, raw JSON.
    return (result[0], result[1], result[2], result[6], result[3], result[4], result[5])


def main() -> None:
    if gr is None:
        raise SystemExit(
            "Gradio is not installed. Run: pip install -e '.[demo]' "
            "and then `python -m payhaq.demo.app`."
        )

    theme = gr.themes.Base(
        primary_hue=gr.themes.colors.orange,
        neutral_hue=gr.themes.colors.stone,
        font=["Instrument Sans", "sans-serif"],
        font_mono=["ui-monospace", "SFMono-Regular", "monospace"],
    ).set(
        body_background_fill="#e8ede4",
        body_text_color="#121814",
        block_background_fill="#f7f9f3",
        block_border_color="#c9d2c5",
        block_label_text_color="#556157",
        block_title_text_color="#121814",
        input_background_fill="#fbfcf8",
        input_border_color="#aab7a8",
        button_primary_background_fill="#14181f",
        button_primary_text_color="#f3eee3",
        button_primary_background_fill_hover="#232b25",
        button_secondary_background_fill="#f7f9f3",
        button_secondary_text_color="#121814",
        border_color_primary="#c9d2c5",
    )

    with gr.Blocks(title="PayHaq — Your payslip owes you", fill_width=False) as demo:
        gr.HTML(HEADER, elem_classes=["ph-plain"])

        with gr.Row(elem_classes=["ph-grid"]):
            with gr.Column(scale=5, min_width=320, elem_classes=["ph-panel"]):
                gr.HTML(
                    '<div class="ph-panel-head"><h2>Payslip</h2><span>Input</span></div>',
                    elem_classes=["ph-plain"],
                )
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
                    lines=9,
                    placeholder="Paste a standard or independent payslip text here…",
                )
                button = gr.Button(
                    "Audit payslip",
                    variant="primary",
                    elem_classes=["ph-primary"],
                )
                gr.HTML(
                    '<p class="ph-hint">The parser reads the text, then the rule engine '
                    "recomputes each statutory line. Nothing is hardcoded to a sample.</p>",
                    elem_classes=["ph-plain"],
                )

            with gr.Column(scale=6, min_width=340, elem_classes=["ph-panel"]):
                gr.HTML(
                    '<div class="ph-panel-head"><h2>Finding ledger</h2><span>Output</span></div>',
                    elem_classes=["ph-plain"],
                )
                summary = gr.Markdown(elem_classes=["ph-summary"])
                total = gr.HTML(elem_classes=["ph-plain"])
                gr.Markdown("## Findings", elem_classes=["ph-h2"])
                table = gr.HTML()
                tax = gr.Markdown(elem_classes=["ph-tax"])

        with gr.Column(elem_classes=["ph-panel", "ph-followup"]):
            gr.HTML(
                '<div class="ph-panel-head"><h2>Letter &amp; evidence</h2><span>Follow-up</span></div>',
                elem_classes=["ph-plain"],
            )
            with gr.Row():
                with gr.Column(scale=2, min_width=300):
                    letter = gr.Textbox(
                        label="Ask-HR letter",
                        lines=9,
                        elem_classes=["ph-letter"],
                    )
                with gr.Column(scale=1, min_width=260):
                    evidence = gr.File(label="Download evidence pack")
                    with gr.Accordion("Audit JSON", open=False):
                        raw = gr.Textbox(lines=12, show_label=False)

        gr.HTML(FOOTER, elem_classes=["ph-plain"])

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
        theme=theme,
        css=CSS,
        footer_links=[],
    )


if __name__ == "__main__":
    main()
