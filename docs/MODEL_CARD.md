# Model Card — PayHaq Audit 4B (v0)

> **Status:** training completed on 12 December 2026 (run `f21521c0-38b7-4ef2-bc94-e98b316726de`, 3/3 iterations, eval loss `0.0134`). The adapter downloaded cleanly. The local adversarial eval is complete: **30/30 valid JSON, numeric-field F1 0.988, finding F1 0.952, rupee MAE ₹3.56, exact total 0.933, clean FP 0.00**. In-generator (35 rows) finding F1 1.00 and the clean control (34 rows) 0 false positives.
>
> The platform's 100–0 base-vs-adapted chart is a binary judge result, not the task metric. Local rule-engine evaluation shows the adapted model moving adversarial finding F1 from 0.0 (4B proxy) to 0.952, exact total from 0.40 to 0.933, and clean FP from 1.00 to 0.00. The platform judge likely compared natural-language helpfulness rather than the structured extraction; this is reported, not hidden.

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
| Artifact check | Website archive `adaption_qwen3_5_4b_train_f21521c0.tgz` is SHA-256-identical to the downloaded checkpoint |
| Platform win rate | base 100 / adapted 0 (binary judge); see §5 |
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
| Tuned Qwen3.5-4B (in-generator) | 1.00 | 1.00 | ₹0 | 1.00 | 1.00 | 0.00 |
| Tuned Qwen3.5-4B (adversarial) | 0.952 | 0.988 | ₹3.56 | 0.93 | 1.00 | 0.00 |
| Tuned Qwen3.5-4B (clean control) | n/a (no gold findings) | 1.00 | ₹0 | 1.00 | 1.00 | 0.00 |

**Report the out-of-generator row.** A model that only works on the simulator is a demo, not a release.

**Reading the adversarial row:** all 20 core six-type findings are recovered (PF, ESI, PT, overtime, unauthorised; F1 0.952). Two overtime false positives remain. The illustrative minimum-wage check is **off by default**: when enabled, it adds 5 false positives on prompts that omit state/zone/skill, so it is an opt-in extra, not part of the six-type score. The model still invents an employer/state on prompts that omit them; those admin-field hallucinations do not change the core rupee findings.

**Local eval protocol:** `mlx-community/Qwen3.5-4B-MLX-4bit` (4-bit) + the PEFT adapter, greedy decoding, `enable_thinking=False`, max 1100 tokens. The Adaption run trained on `togethercomputer/Qwen3.5-4B`; the public `Qwen/Qwen3.5-4B` is used because the Together repo is gated. We assume the two are the same released weights; this is an approximation, not a bit-identical reproduction.

**Sample sizes:** the tuned in-generator and clean-control rows are stratified samples; the 30-row adversarial set is run in full. Baseline rows are full splits. Small samples mean the tuned numbers are a signal, not a precise estimate.

### Platform win rate

Adaption's AutoScientist dashboard shows **base 100, adapted 0** for this run. That is the platform's binary judge, not the rule-engine task metric.

![Adaption AutoScientist win rate: base 100, adapted 0](adaption-win-rates.png) The judge's rubric and generation cap are not exposed, and the platform's generations were not downloadable with the adapter. We report the chart rather than omit it.

The local eval uses the same adapter, the same test rows, and the actual extraction + audit task. It shows the opposite direction: adversarial finding F1 0.00 → 0.952, exact total 0.40 → 0.933, clean FP 1.00 → 0.00, numeric-field F1 0.919 → 0.988. The most likely explanations for the platform result are (a) the judge rewards free-form helpfulness over structured JSON, (b) a generation cap truncates the ~980-token gold JSON, or (c) the judge compares outputs that were never parsed. We cannot confirm which without the platform's eval data.

## 6. Limitations

- Synthetic payslips may be cleaner than real PDFs.
- The minimum-wage table is illustrative.
- TDS is recorded, not fully audited.
- The model may miss a finding; the rule engine is the arithmetic backstop.
- On prompts that omit employer/state/zone/skill, the model can invent plausible values. The audit should skip state-specific checks when those fields are not explicit; v0 does not yet do that. This is why the illustrative minimum-wage check is opt-in; it added 5 false positives when enabled on the adversarial set.
- Two overtime false positives remain after the rule-engine `"ot"`/"Other Allowances" fix; core six-type recall is 1.00, precision 0.909.
- Karnataka-only; other states need their own rule pack.

## 7. Ethical considerations

- **Worker privacy:** redact the employee name, UAN, and bank account; PAN/address are not displayed; do not store uploads.
- **Retaliation:** warn the worker; do not require employer identity; provide a human escalation.
- **No legal advice:** every output says “audit, not legal advice.”
- **Human review:** a qualified professional should review before a claim.

## 8. Citation

> PayHaq Audit 4B (2026). A Karnataka-first payslip auditor. GitHub: j4yop/payhaq.
