# PayHaq — Build Status

**Target submission:** 16 December 2026. **Deadline:** 17 December 2026, 11:59 PM IST.

| Stage | Status | Evidence |
|---|---|---|
| 0 — Repo, env, credits | **Done** | Public repo `j4yop/payhaq`; CI green; 54 tests; Adaption key authenticated; AdaptYourWorld voucher made the run free. |
| 1 — Rule pack + gold cases | **Done** | `src/payhaq/rules/`, 20 deterministic gold cases, 5 hand-computed spot checks, `docs/RULES.md`. |
| 2 — Dataset | **Done** | 2,000 train rows (1,400 standard + 300 independent + 300 noisy), 250 dev, 250 `test_in`, 30 adversarial `test_out`, 200 clean controls. 0 validation errors, 0 prompt overlap. `docs/DATA_CARD.md`. |
| 3 — Gate | **Done — GO** | 4B proxy: numeric-field F1 1.00 clean / 0.919 adversarial; finding F1 0.286 / 0.0; clean FP 1.00. The fine-tune has a real job. `docs/GO_NO_GO.md`. |
| 4 — SFT run | **Done** | Qwen3.5-4B, LoRA r32/α64, 4 epochs, 3/3 AutoScientist iterations, eval loss `0.0134`. Run `f21521c0-38b7-4ef2-bc94-e98b316726de`; dataset `148b5747-96cf-4fbc-9824-4b17c85080c9`; adapter downloaded (162 MB). |
| 4 — Tuned eval | **Done** | `test_out` 30/30 valid JSON; numeric-field F1 0.988; finding F1 0.952; MAE ₹3.56; exact total 0.933; clean FP 0.00; pay_date 0.867. `test_in` finding F1 1.00; clean control 0 FP. Rule-engine `"ot"`/“Other Allowances” bug fixed; minimum-wage check made opt-in. |
| 5 — Demo | **Done** | Permanent browser demo: https://payhaq-web.vercel.app/app.html (Pyodide, no server). Full Gradio demo: https://74f1c825d583311576.gradio.live (temporary). |
| 6 — Release | **Partial** | HF adapter public: https://huggingface.co/j4yop/payhaq-audit-4b. GitHub repo and release v0.1.0 public (adapter, dataset, video). Permanent browser demo: https://payhaq-web.vercel.app/app.html. Kaggle is staged at `artifacts/kaggle-payhaq` and automated in `scripts/publish_kaggle.py`; upload needs `KAGGLE_USERNAME` / `KAGGLE_KEY`. A full Gradio server host is optional (Render one-click or HF PRO). |
| 7 — Submit | **Pending** | Idea description and 34.6-second video are ready; final links, logged-out check, HackCulture form. |

## What is left

- [x] Finish the in-generator/clean tuned rows and add the platform 100–0 caveat.
- [x] Wire the tuned extraction into the full Gradio demo as an optional toggle.
- [x] Upload the HF adapter and publish the permanent browser demo.
- [ ] Kaggle release (needs keys; optional if the form accepts HF + GitHub).
- [ ] Optional: full Gradio server host (Render one-click, or HF PRO for a Space).
- [x] Record the 34.6-second video and attach it to the GitHub release.
- [x] Make the GitHub repo public.
- [x] Rewrite the README with problem, solution, Adaption usage, architecture, evaluation, and the five judging criteria.
- [ ] Replace any remaining placeholders, verify every link logged out, submit, screenshot confirmation.

## Non-negotiables

- No real payslips or PII in the repo, demo, or logs.
- No hardcoded answers or gimmicks: the demo reads the payslip, the rule engine computes the delta.
- Report the out-of-generator `test_out` result, even if it is weaker than `test_in`.
- Deadline: **16 December 2026** (do not use the 17th buffer unless something breaks).
