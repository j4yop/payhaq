# PayHaq

**Your payslip owes you.**

PayHaq is an India-first payslip auditor. Paste an Indian payslip; PayHaq checks PF, ESI, professional tax, overtime, and Form V — and returns the exact rupees owed, the rule that applies, and an “ask HR” letter. It also surfaces TDS and tax-break items that need a second look. An illustrative minimum-wage check is available but off by default because a payslip may not carry zone/skill.

**Live demo (permanent, no install):** **https://payhaq-live.vercel.app/app.html** — the same Python rule engine runs locally in your browser via WebAssembly; no payslip leaves the page. **Landing page:** **https://payhaq-live.vercel.app**. **Full Gradio demo (temporary share, while the project Mac is on):** https://47dd965d32b4f8b8f2.gradio.live.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/j4yop/payhaq)

The browser demo is the permanent public path. A Render one-click deploy is available if you want the full Gradio UI with a server. HF Gradio Spaces now require a PRO subscription; the model adapter is on Hugging Face and the code/data/video are in the GitHub release.

![PayHaq demo — the PF-error sample reports ₹3,816 owed](docs/demo.png)

> **Status (13 Dec 2026):** Qwen3.5-4B SFT **completed** on Adaption — 3/3 iterations, eval loss `0.0134`, adapter downloaded. The platform's 100–0 base-vs-adapted chart is a binary judge result, not the task metric; its rubric and generation cap are not exposed. The local rule-engine eval is the primary evidence: adversarial 30/30 valid JSON, numeric-field F1 0.988, finding F1 0.952, MAE ₹3.56, exact total 0.933, clean FP 0.00; in-generator finding F1 1.00 and clean control 0 false positives. The Stage 3 gate remains the honest baseline: the 4B proxy extracts numeric fields well (numeric-field F1 1.00 clean / 0.919 adversarial) but misses `pay_date` (clean FP 1.00), so the rule engine stays the arithmetic backstop. The live demo already supports pasted payslips, PII redaction, evidence-pack download, and a Hindi summary toggle.

---

## Why

Indian payslips are hard to verify. Workers cannot easily check whether PF was calculated on the right base, whether ESI should have been deducted, whether professional tax used the correct state slab, whether the TDS needs reconciliation with Form 26AS/AIS, whether overtime was paid at twice the ordinary rate, or whether the basic/DA structure complies with the Code on Wages.

Payroll software is built for employers. Employees have almost no tool to audit their own payslip. PayHaq is the employee-side audit.

## What judges can try

1. Open the **browser demo** and keep the **PF-error** sample. Press **Audit payslip**.
2. Confirm the finding: PF is `₹6,816.00`, the lawful cap is `₹3,000.00`, so `₹3,816.00` is owed. The table cites the Code on Social Security and the PF ceiling.
3. In the **full Gradio demo**, switch to **clean_payslip.json** and **हिंदी** — the audit reports no finding in Hindi.
4. In the **full Gradio demo**, scroll to **Tax-break leads**: PF/80C, TDS reconciliation, and NPS visibility, clearly marked as leads, not tax advice.
5. In the **full Gradio demo**, download the evidence pack. In either demo, paste the text of a synthetic payslip to see the extraction path.
6. In the **full Gradio demo**, switch **Extraction engine** to **Tuned Qwen3.5-4B (slow)** to run the released adapter end-to-end. First use loads a 3 GB model and takes ~30–60 s per payslip; the default **Rules (fast)** path is instant. The browser demo and the public CPU Space keep Rules only.

All samples are synthetic. Do not paste real PII.

## Quickstart

```bash
# 1. Install (Python 3.12+)
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. Run the tests
pytest -q

# 3. Generate a small synthetic dataset
python scripts/generate_dataset.py --rows 50 --out data/demo.jsonl

# 4. Generate the three demo samples
python scripts/make_samples.py

# 5. Audit a sample with the rule engine
python -m payhaq.cli audit samples/pf_error_payslip.json

# 6. Launch the demo (requires the demo extra)
pip install -e ".[demo]"
python -m payhaq.demo.app
```

## Repository layout

```text
payhaq/
├── docs/                  # workflow, rules, eval, architecture, cards
├── research/              # the deep research, council report, naming record
├── src/payhaq/
│   ├── schema.py          # Payslip / Finding / Audit dataclasses
│   ├── rules/             # PF, ESI, PT, overtime, Form V, optional min wage, audit
│   ├── simulator/         # payroll simulator, error injector, renderer, dataset
│   ├── eval/              # metrics and eval harness
│   └── demo/              # Gradio demo
├── scripts/               # dataset, samples, training, publishing
├── samples/               # three inspectable payslips
├── tests/                 # rule-engine and simulator tests
├── data/                  # generated datasets (gitignored)
├── artifacts/             # checkpoints, reports (gitignored)
└── .github/               # CI and issue templates
```

## The build workflow

The stage-wise plan is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md). The short version:

| Stage | Goal | Gate |
|---|---|---|
| **0** | Repo, accounts, credits, local env | `pytest` green |
| **1** | Rule pack, schema, 20 gold payslips | 20/20 hand-checked |
| **2** | Simulator, 2,000 rows, out-of-generator, clean controls | Data card complete |
| **3** | Base model + calculator baseline | **Go/no-go:** if base+tool F1 ≥ 0.75, pivot or narrow |
| **4** | AutoScientist SFT, 3 iterations, eval | Tuned beats base on held-out |
| **5** | Gradio demo, samples, Hindi toggle, evidence pack | Demo works logged out |
| **6** | HF + Kaggle release, model card, repro | Links public and tested |
| **7** | Idea description, video, submission | Submitted by 16 Dec |

The Stage 3 baseline is documented in [`docs/GO_NO_GO.md`](docs/GO_NO_GO.md): the regex baseline is perfect on the clean template and fails on the adversarial layout, which is the model's real job. The exact Adaption upload/training/eval commands are in [`docs/ADAPTION-RUNBOOK.md`](docs/ADAPTION-RUNBOOK.md).

## Results so far

| System | Split | Numeric-field F1 | Finding F1 | Rupee MAE | Clean FP |
|---|---|---:|---:|---:|---:|
| Rule engine (structured input) | — | 1.00 | 1.00 | ₹0 | 0.00 |
| Regex parser + rules | `test_in` | 1.00 | 1.00 | ₹0 | 0.00 |
| Regex parser + rules | `test_out` (adversarial) | 0.00 | 0.00 | ₹631.70 | 0.00 |
| Qwen3-4B proxy | `test_in` | 1.00 | 0.286 | ₹0 | 1.00 |
| Qwen3-4B proxy | `test_out` (adversarial) | 0.919 | 0.00 | ₹696.37 | 1.00 |
| Tuned Qwen3.5-4B + rules | `test_in` | 1.00 | 1.00 | ₹0 | 0.00 |
| Tuned Qwen3.5-4B + rules | `test_out` (adversarial) | 0.988 | 0.952 | ₹3.56 | 0.00 |
| Tuned Qwen3.5-4B + rules | `clean_control` | 1.00 | n/a | ₹0 | 0.00 |

The regex parser is perfect on its own template and fails on the adversarial layout. The 4B proxy extracts numbers but misses `pay_date`, so Form V flags clean payslips. That gap is the fine-tune’s job. The tuned model recovers all 20 core findings (F1 0.952) with exact totals on 93% of rows and a ₹3.56 mean error; the illustrative minimum-wage check is off by default because it false-positives when the prompt omits state/zone/skill. The platform’s 100–0 win-rate chart is a binary judge result, not the task metric (see the model card). UAN and bank account are redacted in the demo and are not part of the numeric-field score.

## The model vs the rules

PayHaq deliberately separates two jobs:

- **The model** reads messy payslips: extracts fields, localizes likely errors, and explains the finding. This is the fine-tuned Qwen3.5-4B model (LoRA, SFT).
- **The rules engine** verifies the arithmetic and the statutory limits: PF, ESI, PT, overtime, Form V, plus an optional illustrative minimum-wage check. It is deterministic, testable, and auditable.

The model is not asked to do arithmetic it cannot verify. The rules engine is not asked to read a PDF. That division is the core design.

## Legal scope

**Karnataka first.** The rule pack covers:

- Code on Wages, 2019 (effective 21 Nov 2025) and the Code on Wages (Central) Rules, 2026 (8 May 2026)
- Code on Social Security, 2020 (PF/ESI)
- Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976
- Karnataka Shops and Commercial Establishments Act, 1961
- Karnataka minimum wages notification dated 22 May 2026
- Income-tax Act, 2025, Section 392 (TDS)
- Digital Personal Data Protection Act, 2023

**PayHaq is an audit assistant, not legal or tax advice.** Verify the current notification before relying on a finding. The rule pack is date-versioned; Karnataka and central rules can change.

## Research

The full research package is in [`research/`](research/):

- `adaptive-intelligence-challenge-2026-winning-project.md` — the eight-idea research, council verdict, market evidence
- `paystubguard-india-build-plan.md` — the active India build plan
- `naming-decision.md` — the five-advisor naming council and conflict checks
- `council-report-2026-12-09.html` — the visual council report
- `council-transcript-2026-12-09.md` — the full advisor and peer-review transcript
- `ideas-dossier.md` — the eight idea specs and scoring rubric

## License

MIT for the code. The research documents are provided for context; see [`LICENSE`](LICENSE).

## Disclaimer

PayHaq is a hackathon prototype. It is not a law firm, payroll processor, or tax adviser. Do not upload real payslips containing personal data to the public demo; use the synthetic samples.
