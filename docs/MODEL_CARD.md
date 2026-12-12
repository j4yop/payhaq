# Model Card — PayHaq Audit 4B (v0)

> **Status:** training completed on 12 December 2026 (run `f21521c0-38b7-4ef2-bc94-e98b316726de`, 3/3 iterations, eval loss `0.0134`). The adapter downloaded cleanly. The platform's `best_win_rate` is `0.0`; the likely cause is an evaluation generation cap below the 980-token gold length, because the platform cap is not exposed. The local MLX eval uses a 1100-token cap. Tuned rows below are pending that run.

## 1. Model details

| Field | Value |
|---|---|
| Model name | PayHaq Audit 4B |
| Base model | `Qwen/Qwen3.5-4B` |
| Method | SFT (instruction), LoRA |
| Iterations | 3 (`max_iterations=3`, app default) |
| Epochs | 4 |
| LoRA | rank 32, alpha 64, all linear layers |
| Target win rate | 0.70 |
| Training data | PayHaq Synthetic Payslips v0 (2,000 rows; 531 clean) |
| Dataset ID | `148b5747-96cf-4fbc-9824-4b17c85080c9` |
| Training run | `f21521c0-38b7-4ef2-bc94-e98b316726de` |
| Run status | `succeeded`, 3/3 iterations, eval loss `0.0134`, 92 steps |
| Adapter | 162 MB PEFT LoRA (`artifacts/best-checkpoint`) |
| Platform win rate | `0.0` — likely an eval artifact: gold completions run up to 980 tokens, and the platform's serving cap is not exposed. Local eval uses 1100 tokens. |
| Language | English training; Hindi UI localization only |
| License | Adapter: Apache-2.0 (inherits the base model); code: MIT |

## 2. Intended use

PayHaq reads an Indian payslip, extracts the fields, and localizes payroll errors. A deterministic rule engine then computes the rupee delta and cites the rule. The model is designed for **Karnataka, salaried employees, six error types**, and a worker-facing audit demo.

## 3. Out of scope

- Legal or tax advice.
- Other Indian states (different PT, minimum wages, Shops Acts).
- Tax filing or return preparation.
- Real PII in the public demo.
- Final authority on a wage claim (human review required).

## 4. Training data

- 2,000 synthetic Karnataka payslips (531 clean, 26.6%): 1,400 standard + 300 independent + 300 noisy.
- Exact labels from a payroll simulator + rule engine.
- Six error types: PF wrong base, ESI wrongly deducted, PT wrong, overtime not 2×, unauthorised deduction, Form V missing.
- No Hindi training rows in v0. The demo localizes the summary and letter; the model itself is English-only.

## 5. Evaluation

| System | Finding F1 | Numeric-field F1 | Rupee MAE | Exact total | JSON valid | Clean FP |
|---|---:|---:|---:|---:|---:|---:|
| Rule engine (structured) | 1.00 | 1.00 | ₹0 | 1.00 | 1.00 | 0.00 |
| Qwen3-4B proxy (clean split) | 0.286 | 1.00 | ₹0 | 1.00 | 1.00 | 1.00 |
| Qwen3-4B proxy (adversarial) | 0.00 | 0.919 | ₹696.37 | 0.40 | 0.80 | 1.00 |
| Tuned Qwen3.5-4B (in-generator) | pending | pending | pending | pending | pending | pending |
| Tuned Qwen3.5-4B (adversarial) | pending | pending | pending | pending | pending | pending |
| Tuned Qwen3.5-4B (clean control) | pending | pending | pending | pending | pending | pending |

**Report the out-of-generator row.** A model that only works on the simulator is a demo, not a release.

**Local eval protocol:** `mlx-community/Qwen3.5-4B-MLX-4bit` (4-bit) + the PEFT adapter, greedy decoding, `enable_thinking=False`, max 1100 tokens. The Adaption run trained on `togethercomputer/Qwen3.5-4B`; the public `Qwen/Qwen3.5-4B` is used because the Together repo is gated. We assume the two are the same released weights; this is an approximation, not a bit-identical reproduction.

**Sample sizes:** the tuned in-generator and clean-control rows are stratified samples; the 30-row adversarial set is run in full. Baseline rows are full splits. Small samples mean the tuned numbers are a signal, not a precise estimate.

## 6. Limitations

- Synthetic payslips may be cleaner than real PDFs.
- The minimum-wage table is illustrative.
- TDS is recorded, not fully audited.
- The model may miss a finding; the rule engine is the arithmetic backstop.
- Karnataka-only; other states need their own rule pack.

## 7. Ethical considerations

- **Worker privacy:** redact PAN, UAN, bank account, address; do not store uploads.
- **Retaliation:** warn the worker; do not require employer identity; provide a human escalation.
- **No legal advice:** every output says “audit, not legal advice.”
- **Human review:** a qualified professional should review before a claim.

## 8. Citation

> PayHaq Audit 4B (2026). A Karnataka-first payslip auditor. GitHub: j4yop/payhaq.
