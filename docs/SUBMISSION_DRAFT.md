# PayHaq — HackCulture Submission Draft

> **Status:** training complete (3/3 iterations, eval loss `0.0134`); tuned local eval running. Replace `[TUNED_RESULTS]`, `[HF_LINK]`, `[KAGGLE_LINK]`, and `[VIDEO_LINK]` after the MLX eval and release uploads.

---

## 1. One-liner

**PayHaq — your payslip owes you.** Upload an Indian payslip; PayHaq audits PF, ESI, professional tax, TDS, overtime, and Form V, and returns the exact rupees owed with the rule citation and an “ask HR” letter.

## 2. The problem

Indian payslips are hard to verify. Workers cannot easily check whether:

- PF was calculated on basic + DA, not gross, and capped at ₹25,000.
- ESI should have been deducted at all (gross ≤ ₹21,000).
- Professional tax matches the Karnataka slab.
- Overtime was paid at twice the ordinary rate.
- The wage slip contains the mandatory Form V fields.

Payroll software is built for employers. Employees have almost no audit tool. Legal aid is manual and underfunded.

## 3. The solution

PayHaq reads the payslip and returns a structured audit:

- extracted employee/employer/pay-period fields,
- line-by-line findings with expected/actual/delta,
- the exact rule citation,
- a total rupee figure,
- an “ask HR” letter,
- a downloadable evidence pack.

The model extracts; a deterministic rule engine audits. That division keeps the arithmetic verifiable.

## 4. Dataset

- 2,000 synthetic Karnataka payslips: 1,400 standard + 300 independent + 300 noisy.
- 531 clean (26.6%), 1,469 with known errors.
- Six error types: PF wrong base, ESI wrongly deducted, PT wrong, overtime not 2×, unauthorised deduction, Form V missing.
- 30-row adversarial out-of-generator set from a separate renderer.
- 200-row clean control.
- 0 validation errors; 0 prompt overlap across splits.
- Data card: `docs/DATA_CARD.md`.

## 5. Model

- Base: **Qwen/Qwen3.5-4B**
- Method: SFT (instruction), LoRA
- Epochs: 4
- LoRA rank 32, alpha 64
- AutoScientist iterations: 3, target win rate 0.70
- Training run: `f21521c0-38b7-4ef2-bc94-e98b316726de`
- Dataset: `148b5747-96cf-4fbc-9824-4b17c85080c9`
- Cost: 0 credits (AdaptYourWorld voucher)
- Model card: `docs/MODEL_CARD.md`

## 6. Results so far

| System | Finding F1 | Extraction F1 | Rupee MAE | Exact total | JSON valid | Clean FP |
|---|---:|---:|---:|---:|---:|---:|
| Rule engine (structured) | 1.00 | 1.00 | ₹0 | 1.00 | 1.00 | 0.00 |
| Base Qwen3-4B (clean) | 0.286 | 1.00 | ₹0 | 1.00 | 1.00 | 1.00 |
| Base Qwen3-4B (adversarial) | 0.00 | 0.919 | ₹696.37 | 0.40 | 0.80 | 1.00 |
| Tuned Qwen3.5-4B | `[TUNED_RESULTS]` | `[TUNED_RESULTS]` | `[TUNED_RESULTS]` | `[TUNED_RESULTS]` | `[TUNED_RESULTS]` | `[TUNED_RESULTS]` |

**What the base result shows:** the 4B proxy extracts numeric fields well but misses `pay_date` and finding precision; that is the gap the fine-tune targets. The tuned row will be filled after the run.

## 7. Why it can win

1. **Exact, verifiable labels.** The simulator generates known errors and exact rupee deltas — the CashSage/PolyChart pattern Adaption’s judges have rewarded.
2. **A dataset that does not exist.** Public Indian payslip data is employer-side and fragmented; no open employee-side audit dataset exists.
3. **A visceral live demo.** “You were underpaid ₹3,816” is a number a judge can verify by hand.
4. **Real-world impact.** PF/ESI/PT/TDS errors, minimum-wage violations, and delayed wages are common; the Code on Wages universalises rights but enforcement is complaint-driven.
5. **7-day feasible.** 4B LoRA SFT, 2,000 rows, a Gradio demo, HF + Kaggle open release.

## 8. Demo

Local rule-engine baseline:

```bash
cd ~/payhaq
source .venv/bin/activate
make demo
```

Public demo: **https://d9691574f21b51a766.gradio.live** (temporary Gradio share, up to one week; the HF Space is the permanent link).

Features:

- pick a sample or paste a payslip,
- findings table + total + citations,
- “ask HR” letter,
- evidence-pack download,
- PII redaction,
- English/हिंदी summary toggle.

## 9. Open release

- Hugging Face: `[HF_LINK]`
- Kaggle: `[KAGGLE_LINK]`
- GitHub: https://github.com/j4yop/payhaq
- 90-second video: `[VIDEO_LINK]`

## 10. 90-second video script

| Time | Shot | Voiceover |
|---|---|---|
| 0–8s | PayHaq logo + tagline | “Your payslip owes you. PayHaq finds what’s missing.” |
| 8–20s | The problem | “PF on the wrong base. ESI above the ceiling. Overtime at 1×. Workers can’t check.” |
| 20–40s | Paste/upload a payslip | “Paste a payslip. PayHaq extracts every line.” |
| 40–60s | Findings table + total | “₹3,816 owed — PF, overtime, professional tax. Here’s the rule.” |
| 60–75s | Letter + evidence pack | “Here’s the letter to HR. Here’s the evidence pack.” |
| 75–90s | Release | “Open weights on Hugging Face and Kaggle. Karnataka-first. English and Hindi. PayHaq — every rupee, your right.” |

## 11. HackCulture fields

| Field | Value |
|---|---|
| Briefly describe your idea | §2–§7 above |
| Kaggle link | `[KAGGLE_LINK]` |
| Hugging Face link | `[HF_LINK]` |
| GitHub | https://github.com/j4yop/payhaq |
| Social links | `[LINKEDIN_POST]`, `[X_POST]` |
| Additional URL | https://d9691574f21b51a766.gradio.live |

## 12. Pre-submit checklist

- [ ] Tuned eval table filled.
- [ ] HF model card public, weights available.
- [ ] Kaggle model/dataset public.
- [ ] Demo Space public, tested logged out.
- [ ] 90-second video uploaded.
- [ ] Idea description final; out-of-generator gap reported.
- [ ] No secrets, real payslips, or unredacted PII in the repo.
- [ ] Submitted by **16 December 2026**.

## 13. Disclaimer

PayHaq is an audit assistant, not a law firm, payroll processor, or tax adviser. The rule pack is Karnataka-first and date-versioned. Verify the current notification before making a claim. The demo uses synthetic samples.
