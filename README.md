# PayHaq

**Your payslip owes you.**

PayHaq is an India-first payslip auditor. Paste an Indian payslip; PayHaq checks
PF, ESI, professional tax, overtime, and Form V, and returns the exact rupees
owed, the rule that applies, an ask-HR letter, and a downloadable evidence pack.
It also surfaces TDS and tax-break leads for a second look.

- **Permanent browser demo:** https://payhaq-web.vercel.app/app.html
- **Landing page:** https://payhaq-web.vercel.app
- **Hugging Face model:** https://huggingface.co/j4yop/payhaq-audit-4b
- **Kaggle dataset:** https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit
- **GitHub release:** https://github.com/j4yop/payhaq/releases/tag/v0.1.0
- **Full Gradio demo:** https://74f1c825d583311576.gradio.live (temporary share; the browser demo is permanent)
- **Demo video:** https://github.com/j4yop/payhaq/releases/download/v0.1.0/payhaq-demo.mp4

![PayHaq browser audit: the PF-error sample reports ₹3,816 owed](docs/demo.png)

---

## The problem

Indian payslips are hard to verify. A worker cannot easily check whether:

- PF was calculated on basic + DA and capped at ₹25,000, or on the wrong base.
- ESI should have been deducted at all (gross ceiling) or at the right rate.
- Professional tax matches the Karnataka slab for that month.
- Overtime was paid at twice the ordinary rate, not 1×.
- The wage slip contains the mandatory Form V fields.
- A deduction is actually authorised by law.

Payroll software is built for employers. Employees have almost no audit tool,
and legal aid is manual. The Code on Wages universalises rights, but enforcement
is complaint-driven: the worker has to notice the error first. That is the gap
PayHaq closes.

## The solution

**One payslip in. A defensible audit out.**

PayHaq splits the job into two parts:

1. **The model reads.** A fine-tuned Qwen3.5-4B LoRA adapter turns a payslip
   into a structured `Payslip` record: employee/employer fields, earnings,
   deductions, employer contributions, gross, net, dates, days, overtime, state,
   zone, and skill category.
2. **The rule engine decides.** A deterministic Python engine recomputes PF, ESI,
   professional tax, overtime, and Form V from that record, compares expected
   with actual, and returns the rupee delta and the rule citation.

The model is never asked to do arithmetic it cannot verify. The rule engine is
never asked to read a messy layout. Every finding is traceable to a line on the
payslip and a rule in the pack.

The output is built for action: a finding ledger, a total, an ask-HR letter, an
evidence pack, and tax-break leads. The permanent browser demo runs the same
Python parser and rule engine locally via WebAssembly, so a judge can try it
without an account and without a server. The full Gradio app adds the Hindi
summary, the evidence pack, and an optional tuned-model extractor.

## Try it in 60 seconds

1. Open **https://payhaq-web.vercel.app/app.html**.
2. Keep the **PF error** sample and press **Audit payslip**.
3. Confirm the ledger: PF deducted `₹6,816.00`, lawful PF `₹3,000.00`, so
   **₹3,816.00** is owed. The rule is the Code on Social Security, 2020 and the
   PF ceiling.
4. Switch to the clean sample: **₹0.00**, no findings. Switch to overtime:
   **₹1,100.00** owed.
5. In the full Gradio demo, switch to **हिंदी**, scroll to **Tax-break leads**,
   download the evidence pack, or choose **Tuned Qwen3.5-4B (slow)** to run the
   released adapter end-to-end.

All samples are synthetic. Do not paste real PII.

## Features

- **PF audit** — 12% of basic + DA, capped at ₹25,000 unless both sides opted
  higher; flags PF charged on gross or above the ceiling.
- **ESI audit** — employee ESI only where gross is within the ceiling; flags
  deductions above it and wrong rates.
- **Karnataka professional tax** — state slab for the month and gross, including
  the February adjustment.
- **Overtime** — twice the ordinary hourly rate, derived from basic + DA over
  paid days; catches 1× or missing overtime. Matches "Overtime" or a standalone
  "OT", never "Other Allowances".
- **Unauthorised deductions** — a narrow allow-list for fines, tools, deposits,
  and uniforms.
- **Form V completeness** — the wage-slip fields an employee needs to verify pay;
  a compliance finding with a zero rupee delta.
- **Tax-break leads** — PF/80C, TDS/26AS reconciliation, and NPS visibility,
  clearly marked as leads, not tax advice.
- **Evidence pack + ask-HR letter** — a shareable Markdown pack and a letter that
  cites each finding and the amount.
- **Privacy by default** — the browser demo never uploads a payslip; the Gradio
  demo redacts the employee name, UAN, and bank account. Use synthetic samples.
- **Two demos** — a permanent, serverless browser audit and a full Gradio app
  with Hindi, evidence, and the optional tuned extractor.

## How we used Adaption

PayHaq was trained and evaluated on Adaption's stack. The run is reproducible
from the IDs below.

| Item | Value |
|---|---|
| Dataset | `148b5747-96cf-4fbc-9824-4b17c85080c9` — 2,000 synthetic Karnataka payslips |
| Upload mode | Raw `prompt` / `completion`; exact structured-JSON completions |
| AutoScientist run | `f21521c0-38b7-4ef2-bc94-e98b316726de` |
| Base model | `Qwen/Qwen3.5-4B` |
| Method | SFT (instruction), LoRA |
| Iterations | 3 / 3 |
| Epochs | 4 |
| LoRA | rank 32, alpha 64, dropout 0, q/k/v/o + gate/up/down projections |
| Optimizer | lr `1e-5`, cosine schedule, warmup `0.08`, batch `max` |
| Result | 92 steps, final train loss `0.0178`, **eval loss `0.0134`** |
| Adapter | 162 MB PEFT LoRA, released on Hugging Face |
| Cost | **0 credits** with the AdaptYourWorld voucher |

**Adaptive Data.** The dataset was uploaded through the Adaption dataset API in
raw mode. We deliberately did not call `datasets.adapt`: the completion is a
deterministic JSON object, and adaptation would rewrite it and destroy the exact
labels. The raw upload is the correct Adaptive Data path for an extraction
target with exact labels.

**AutoScientist.** The run trained three iterations and selected the best LoRA
hyperparameters shown above. The adapter downloaded from the run is
byte-identical (SHA-256) to the archive the Adaption website exposes.

**Visualize / Measure.** The run's Measure dashboard is the available
visualization surface for this run. We inspected train loss, validation loss,
learning rate, and gradient norm, and exported the training state. The curves below are generated from that export:
`docs/adaption-training.svg` and `docs/dataset-coverage.svg`. The loss falls
from `0.262` at step 1 to `0.0178` at step 92, with validation loss `0.0134`.

![Adaption training loss for Qwen3.5-4B LoRA SFT](docs/adaption-training.svg)

![Training set coverage by error type](docs/dataset-coverage.svg)

**The platform's 100–0 chart.** Adaption's AutoScientist dashboard reports
base `100`, adapted `0` on its binary judge. We report it rather than hide it;
its rubric and generation cap are not exposed. It conflicts with the task
metrics in the next section. The local evaluation uses the same adapter, the
actual extraction + rule-engine task, and the full 30-row adversarial set. That
is the primary evidence; the dashboard chart is a platform artifact.

<details>
<summary>Adaption AutoScientist win-rate chart (base 100, adapted 0)</summary>

![Adaption AutoScientist win rate: base 100, adapted 0](docs/adaption-win-rates.png)

</details>

We did **not** use DPO (12,000 preference pairs is outside the budget), Expand
(no Hindi training rows in v0), or Invent (our simulator produces exact labels
and exact rupee deltas; an LLM-generated dataset would be less auditable).

## Architecture

```text
                    Payslip text / sample
                             │
                             ▼
        ┌────────────────────────────────────────┐
        │ Extractor                              │
        │ Qwen3.5-4B LoRA (tuned)                │
        │ or deterministic regex parser          │
        └──────────────────┬─────────────────────┘
                           │ validated Payslip JSON
                           ▼
        ┌────────────────────────────────────────┐
        │ Deterministic rule engine               │
        │ PF · ESI · PT · OT · Form V             │
        │ optional illustrative minimum wage      │
        └──────────────────┬─────────────────────┘
                           │ findings + exact rupee delta + rule
                           ▼
        ┌────────────────────────────────────────┐
        │ Audit output                            │
        │ total · ledger · ask-HR letter          │
        │ evidence pack · tax-break leads         │
        └────────────────────────────────────────┘
```

**Surfaces**

- **Browser demo** (`web/app.html`): Pyodide loads the `payhaq` package, so the
  parser and rule engine run client-side. No server is involved. This is the
  permanent judge-facing demo.
- **Full Gradio demo** (`src/payhaq/demo/app.py`): server-side; adds Hindi,
  evidence pack, tax leads, and an optional MLX tuned extractor. The public
  share is temporary; run it locally with `python -m payhaq.demo.app`.
- **Local tuned eval** (`scripts/eval_tuned_mlx.py`): loads the 4-bit MLX base,
  attaches the PEFT adapter as MLX LoRA, generates JSON, and audits it with the
  same rule engine.

**Repository map**

```text
payhaq/
├── src/payhaq/
│   ├── schema.py            # Payslip / Line / Finding / Audit
│   ├── rules/               # PF, ESI, PT, overtime, Form V, optional min wage
│   ├── simulator/           # payroll simulator, error injector, renderers
│   ├── baseline/            # regex parser + Ollama smoke harness
│   ├── eval/                # metrics + MLX adapter helpers
│   └── demo/                # Gradio app, redaction, letter, evidence, tax leads
├── web/                     # permanent Vercel landing + Pyodide audit + fonts
├── scripts/                 # data, training, eval, HF/Kaggle publishing
├── tests/                   # 54 tests across rules, parser, simulator, demo
├── docs/                    # data/model cards, eval, rules, runbook, hosting
├── Dockerfile, render.yaml  # optional full-Gradio hosting
└── PRODUCT.md               # product truth for the design system
```

## Evaluation

### Protocol

| Split | Rows used | What it tests |
|---|---:|---|
| `test_in` | 35 stratified | Same renderer as training; in-generator |
| `test_out` | **30 (all)** | Separate adversarial renderer; never trained on |
| `clean_control` | 34 stratified | False positives on clean payslips |

The adversarial renderer is totals-first, uses different labels and a different
amount format. It is still synthetic: it tests renderer generalization, not real
OCR. The tuned rows are stratified samples; the 30-row adversarial set is run in
full. Baseline rows are full splits unless noted.

**Metrics:** finding F1 (micro over error types), numeric-field F1 (basic, DA,
gross, net, overtime hours; ₹1 tolerance), rupee MAE on the total underpayment,
exact-total match, JSON validity, clean false-positive rate, and `pay_date`
accuracy. UAN/bank are redacted in the demo and not scored.

### Results

| System | Split | Finding F1 | Numeric F1 | Rupee MAE | Exact total | Clean FP |
|---|---|---:|---:|---:|---:|---:|
| Rule engine (structured input) | — | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rules | `test_in` | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rules | `test_out` | 0.00 | 0.00 | ₹631.70 | 0.333 | 0.00 |
| Qwen3-4B proxy | `test_in` | 0.286 | 1.00 | ₹0 | 1.00 | 1.00 |
| Qwen3-4B proxy | `test_out` | 0.00 | 0.919 | ₹696.37 | 0.40 | 1.00 |
| **Tuned Qwen3.5-4B + rules** | **`test_in`** | **1.00** | **1.00** | **₹0** | **1.00** | **0.00** |
| **Tuned Qwen3.5-4B + rules** | **`test_out`** | **0.952** | **0.988** | **₹3.56** | **0.933** | **0.00** |
| **Tuned Qwen3.5-4B + rules** | **`clean_control`** | **n/a** | **1.00** | **₹0** | **1.00** | **0.00** |

**What the improvement is.** On the adversarial set, the tuned model moves
finding F1 from **0.00 → 0.952**, numeric-field F1 from **0.919 → 0.988**, exact
total from **0.40 → 0.933**, and clean false positives from **1.00 → 0.00**;
rupee MAE falls from **₹696.37 → ₹3.56**. All 20 core six-type findings are
recovered. All 30 adversarial rows are valid JSON at a 1050–1300 token cap; the gold
completions run to ~980 tokens, which is why the platform's unexposed generation
cap is a plausible explanation for its 0 win rate.

**Known gaps.** Two overtime false positives remain; the illustrative
minimum-wage check is opt-in because a prompt may omit zone/skill; the model can
invent an employer/state when the prompt omits them. These are reported in the
model card, not hidden.

## How PayHaq meets the judging criteria

The event's five criteria are quoted in
[`research/adaptive-intelligence-challenge-2026-winning-project.md`](research/adaptive-intelligence-challenge-2026-winning-project.md).

| # | Official criterion | Status | Evidence |
|---|---|---|---|
| 1 | **Measurable performance improvement over baseline** | **Met** | Adversarial finding F1 **0.00 → 0.952**, numeric F1 **0.919 → 0.988**, exact total **0.40 → 0.933**, clean FP **1.00 → 0.00**, MAE **₹696.37 → ₹3.56**. `docs/MODEL_CARD.md`, `docs/GO_NO_GO.md`, `scripts/eval_tuned_mlx.py`. |
| 2 | **Quality and originality of the adapted training dataset** | **Met** | 2,000 synthetic Karnataka payslips: 1,400 standard + 300 independent + 300 noisy; six error types + clean; exact labels from a payroll simulator and rule engine; 30-row out-of-generator adversarial set, 200 clean controls; 0 validation errors; no LLM-as-judge. `docs/DATA_CARD.md`, `src/payhaq/simulator/`. |
| 3 | **Real-world applicability and impact** | **Met** | Worker-side audit for PF/ESI/PT/overtime/Form V; exact rupees, rule citation, ask-HR letter, evidence pack; Karnataka-first; synthetic-only privacy; live permanent browser demo. `docs/RULES.md`, `docs/ARCHITECTURE.md`. |
| 4 | **Technical implementation and use of Adaptive Data, AutoScientist and Visualize** | **Met** | Raw Adaptive Data upload; AutoScientist SFT run; Measure/Visualize loss, LR, grad norm; exported training curve and coverage chart; deterministic rule engine; Pyodide and Gradio surfaces. Dataset `148b…`, run `f215…`, eval loss `0.0134`. |
| 5 | **Open release quality and submission on Kaggle and Hugging Face** | **Met** | HF adapter + model card, Kaggle dataset (adapter + all five data splits + cards + eval harness), GitHub repo, release `v0.1.0` with adapter/dataset/video, data card, eval harness, 54 tests, one-command demo. Kaggle: https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit · `docs/KAGGLE.md`. |

**What a judge can verify in five minutes**

1. Open the permanent browser demo and reproduce ₹3,816 on the PF sample.
2. Read the results table and the baseline comparison.
3. Open the HF model card and check the adapter files.
4. Run `pytest -q` and `python scripts/eval_tuned_mlx.py --help`.
5. Check the GitHub release and the Kaggle dataset: adapter, all five splits,
   video, cards.

## Tech stack

| Layer | Choice |
|---|---|
| Extraction model | Qwen3.5-4B, PEFT LoRA, SFT |
| Training | Adaption AutoScientist (3 iterations), 0-credit AdaptYourWorld voucher |
| Local eval | `mlx-lm`, 4-bit MLX base, PEFT adapter attached as MLX LoRA |
| Audit | Python 3.13, dataclasses, deterministic rules, regex parser, pytest |
| Browser demo | Pyodide 0.28, vanilla HTML/CSS/JS, Vercel |
| Full demo | Gradio 6.33, optional MLX tuned extractor |
| Data | Python payroll simulator + error injector, JSONL |
| Release | Hugging Face Hub, Kaggle Datasets, GitHub Actions/Releases |
| Design | Instrument Serif + Atkinson Hyperlegible, custom ledger system |

## Reproducibility

```bash
git clone https://github.com/j4yop/payhaq
cd payhaq
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,demo]"

pytest -q                      # 54 tests
ruff check .                   # clean

# Permanent browser demo (no server)
cd web && python3 -m http.server 8899
# open http://127.0.0.1:8899/app.html

# Full Gradio demo
python -m payhaq.demo.app
```

**Tuned evaluation** (Apple Silicon; downloads the 3 GB 4-bit base separately):

```bash
python scripts/eval_tuned_mlx.py \
  --data data/test_out.jsonl \
  --max-tokens 1100 \
  --out artifacts/tuned_eval_out.json
```

**Training path:** the exact dataset upload, AutoScientist launch, download, and
eval commands are in [`docs/ADAPTION-RUNBOOK.md`](docs/ADAPTION-RUNBOOK.md).
**Kaggle:** [`docs/KAGGLE.md`](docs/KAGGLE.md).
**Hosting:** [`docs/HOSTING.md`](docs/HOSTING.md).

## Limitations and legal scope

- **Synthetic data.** The training and eval payslips are generated; real
  ADP/Zoho/Keka/greytHR layouts and OCR are out of scope for v0.
- **Karnataka-first.** PT, minimum wages, and the Shops Act are state-specific;
  other states need their own rule pack.
- **No PDF/OCR yet.** The demo accepts pasted text or structured samples.
- **Minimum wage is illustrative and opt-in.** A payslip may not carry zone or
  skill category, so the default audit does not guess.
- **TDS is a lead, not an audit.** Reconcile with Form 26AS/AIS.
- **Admin-field hallucinations.** On prompts that omit employer/state/zone/skill,
  the model can invent plausible values. The core rupee findings are unaffected;
  the model card reports this.
- **Platform chart.** Adaption's 100–0 binary judge is reported, not used as the
  task metric; the local rule-engine eval is the evidence.
- **Not legal or tax advice.** Verify the current notification and consult a
  professional before making a claim.

## Release status

| Artifact | Status |
|---|---|
| Code | Public: https://github.com/j4yop/payhaq |
| GitHub release | Public: adapter, dataset, video: https://github.com/j4yop/payhaq/releases/tag/v0.1.0 |
| Hugging Face | Public: https://huggingface.co/j4yop/payhaq-audit-4b |
| Permanent browser demo | Live: https://payhaq-web.vercel.app/app.html |
| Full Gradio demo | Temporary share: https://74f1c825d583311576.gradio.live |
| Kaggle | Public: adapter, all five splits, cards, eval harness: https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit |

## License and credits

- Code: MIT (`LICENSE`).
- Synthetic data: CC BY 4.0.
- Adapter: Apache-2.0 (inherits the Qwen3.5-4B base license).
- Fonts: Instrument Serif and Atkinson Hyperlegible (SIL OFL).
- Built by Jay Gopal Tripathy ([@j4yop](https://github.com/j4yop)) for the
  Adaptive Intelligence Challenge 2026.
- Research, council, and naming record: [`research/`](research/).

**PayHaq is an audit assistant, not a law firm, payroll processor, or tax
adviser.** Use synthetic samples in the public demo. Do not paste real PII.
