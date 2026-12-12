# PayHaq

**Your payslip owes you.**

PayHaq is an India-first payslip auditor. Upload an Indian payslip; PayHaq checks PF, ESI, professional tax, TDS, minimum wage, overtime, and missed tax breaks — and returns the exact rupees owed, the rule that applies, and an “ask HR” letter.

> **Status:** Stage 3 gate **GO** (12 Dec 2026). The 4B proxy extracts numeric fields well (field F1 1.00 clean / 0.919 adversarial) but is weak at finding precision (F1 0.286 / 0.0) and missed `pay_date` (clean FP 1.00) — the fine-tune has a real job. The Qwen3.5-4B SFT run is training on Adaption, free with the AdaptYourWorld voucher. Stage 5 demo now supports pasted payslips, PII redaction, evidence-pack download, and a Hindi summary toggle.

---

## Why

Indian payslips are hard to verify. Workers cannot easily check whether PF was calculated on the right base, whether ESI should have been deducted, whether professional tax used the correct state slab, whether TDS matches the chosen regime, whether overtime was paid at twice the ordinary rate, or whether the basic/DA structure complies with the Code on Wages.

Payroll software is built for employers. Employees have almost no tool to audit their own payslip. PayHaq is the employee-side audit.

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
│   ├── rules/             # PF, ESI, PT, overtime, minimum wage, Form V, audit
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
| **2** | Simulator, 2,000 rows, out-of-generator, Hindi sample | Data card complete |
| **3** | Base model + calculator baseline | **Go/no-go:** if base+tool F1 ≥ 0.75, pivot or narrow |
| **4** | AutoScientist SFT, 2 iterations, eval | Tuned beats base on held-out |
| **5** | Gradio demo, samples, Hindi toggle, evidence pack | Demo works logged out |
| **6** | HF + Kaggle release, model card, repro | Links public and tested |
| **7** | Idea description, video, submission | Submitted by 16 Dec |

The Stage 3 baseline is documented in [`docs/GO_NO_GO.md`](docs/GO_NO_GO.md): the regex baseline is perfect on the clean template and fails on the adversarial layout, which is the model's real job. The exact Adaption upload/training/eval commands are in [`docs/ADAPTION-RUNBOOK.md`](docs/ADAPTION-RUNBOOK.md).

## The model vs the rules

PayHaq deliberately separates two jobs:

- **The model** reads messy payslips: extracts fields, localizes likely errors, and explains the finding. This is the fine-tuned 4B model (Qwen3.5-4B or Gemma 3 4B, LoRA, SFT).
- **The rules engine** verifies the arithmetic and the statutory limits: PF, ESI, PT, overtime, minimum wage, Form V. It is deterministic, testable, and auditable.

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
