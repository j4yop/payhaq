# Model Card — PayHaq Audit 4B (v0)

> **Status:** template. Fill the eval table and base-model license at release.

## 1. Model details

| Field | Value |
|---|---|
| Model name | PayHaq Audit 4B |
| Base model | `Qwen/Qwen3.5-4B` (or `google/gemma-3-4b-it`) |
| Method | SFT (instruction), LoRA |
| Iterations | 2 (`max_iterations=2`) |
| Target win rate | 0.70 |
| Training data | PayHaq Synthetic Payslips v0 (2,000 rows) |
| Language | English; Hindi sample via Expand |
| License | Code/adapter: MIT; base model license applies (check the base model card) |

## 2. Intended use

PayHaq reads an Indian payslip, extracts the fields, and localizes payroll errors. A deterministic rule engine then computes the rupee delta and cites the rule. The model is designed for **Karnataka, salaried employees, six error types**, and a worker-facing audit demo.

## 3. Out of scope

- Legal or tax advice.
- Other Indian states (different PT, minimum wages, Shops Acts).
- Tax filing or return preparation.
- Real PII in the public demo.
- Final authority on a wage claim (human review required).

## 4. Training data

- 2,000 synthetic Karnataka payslips, 25% clean.
- Exact labels from a payroll simulator + rule engine.
- Six error types: PF wrong base, ESI wrongly deducted, PT wrong, overtime not 2×, unauthorised deduction, Form V missing.
- Hindi sample via Adaption Expand.

## 5. Evaluation

| System | Finding F1 | Extraction F1 | Rupee MAE | Exact total | JSON valid | Clean FP |
|---|---:|---:|---:|---:|---:|---:|
| Rule engine | | | | | | |
| Base model | | | | | | |
| Base + calculator | | | | | | |
| Tuned (in-generator) | | | | | | |
| Tuned (out-of-generator) | | | | | | |
| Tuned (Hindi) | | | | | | |

**Report the out-of-generator row.** A model that only works on the simulator is a demo, not a release.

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
