# PayHaq — Build Status

**Target submission:** 16 December 2026. **Deadline:** 17 December 2026, 11:59 PM IST.

| Stage | Status | Evidence |
|---|---|---|
| 0 — Repo, env, credits | **Done** | Private repo `j4yop/payhaq`; CI green; 51 tests; Adaption key authenticated; AdaptYourWorld voucher made the run free. |
| 1 — Rule pack + gold cases | **Done** | `src/payhaq/rules/`, 20 deterministic gold cases, 5 hand-computed spot checks, `docs/RULES.md`. |
| 2 — Dataset | **Done** | 2,000 train rows (1,400 standard + 300 independent + 300 noisy), 250 dev, 250 `test_in`, 30 adversarial `test_out`, 200 clean controls. 0 validation errors, 0 prompt overlap. `docs/DATA_CARD.md`. |
| 3 — Gate | **Done — GO** | 4B proxy: field F1 1.00 clean / 0.919 adversarial; finding F1 0.286 / 0.0; clean FP 1.00. The fine-tune has a real job. `docs/GO_NO_GO.md`. |
| 4 — SFT run | **Done** | Qwen3.5-4B, LoRA r32/α64, 4 epochs, 3/3 AutoScientist iterations, eval loss `0.0134`. Run `f21521c0-38b7-4ef2-bc94-e98b316726de`; dataset `148b5747-96cf-4fbc-9824-4b17c85080c9`; adapter downloaded (162 MB). |
| 4 — Tuned eval | **In progress** | Local MLX 4-bit eval with a 1100-token cap on `test_in`, `test_out`, and `clean_control`. Report lands in `artifacts/tuned_eval.json`; numbers go into the model card and submission. |
| 5 — Demo | **Done** | Live public demo: https://d9691574f21b51a766.gradio.live. Paste or sample, PII redaction, findings table, ask-HR letter, evidence pack, Hindi toggle. 3 samples. |
| 6 — Release | **Blocked on credentials** | HF Space bundle builds and runs locally (`artifacts/space`). Upload needs `HF_TOKEN`. Kaggle release needs `KAGGLE_USERNAME` / `KAGGLE_KEY`. GitHub repo is private until submission. |
| 7 — Submit | **Pending** | Idea description, 90-second video, final links, HackCulture form. |

## What is left

- [ ] Finish the tuned MLX eval and fill the tuned rows.
- [ ] Wire the tuned extraction into the demo if it beats the regex parser on `test_out`; otherwise keep the rule engine and narrow the claim.
- [ ] Upload the HF Space (token) and the model/dataset (HF + Kaggle credentials).
- [ ] Record the 90-second video and upload it somewhere public.
- [ ] Replace placeholders in `docs/SUBMISSION_DRAFT.md`, verify every link logged out, make the repo public, submit.

## Non-negotiables

- No real payslips or PII in the repo, demo, or logs.
- No hardcoded answers or gimmicks: the demo reads the payslip, the rule engine computes the delta.
- Report the out-of-generator `test_out` result, even if it is weaker than `test_in`.
- Deadline: **16 December 2026** (do not use the 17th buffer unless something breaks).
