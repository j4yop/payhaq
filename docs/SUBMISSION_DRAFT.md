# PayHaq — HackCulture Submission Draft

> **Status:** final. SFT 3/3 (eval loss `0.0134`); tuned eval complete; HF adapter and permanent browser demo are live. Kaggle is the only optional gap (needs `KAGGLE_USERNAME` / `KAGGLE_KEY`); the GitHub release mirrors the adapter, dataset, and video.

---

## 1. One-liner

**PayHaq — your payslip owes you.** Paste an Indian payslip; PayHaq audits PF, ESI, professional tax, overtime, and Form V, and returns the exact rupees owed with the rule citation and an “ask HR” letter. TDS and tax-break items are surfaced as leads for a second look, not as automatic findings.

## 2. The problem

Indian payslips are hard to verify. Workers cannot easily check whether:

- PF was calculated on basic + DA, not gross, and capped at ₹25,000.
- ESI should have been deducted at all (gross ≤ ₹21,000).
- Professional tax matches the Karnataka slab.
- Overtime was paid at twice the ordinary rate.
- The wage slip contains the mandatory Form V fields.
- The TDS shown on the payslip matches Form 26AS/AIS (a reconciliation lead, not an automatic finding).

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

| System | Finding F1 | Numeric-field F1 | Rupee MAE | Exact total | JSON valid | Clean FP |
|---|---:|---:|---:|---:|---:|---:|
| Rule engine (structured) | 1.00 | 1.00 | ₹0 | 1.00 | 1.00 | 0.00 |
| Qwen3-4B proxy (clean) | 0.286 | 1.00 | ₹0 | 1.00 | 1.00 | 1.00 |
| Qwen3-4B proxy (adversarial) | 0.00 | 0.919 | ₹696.37 | 0.40 | 0.80 | 1.00 |
| **Tuned Qwen3.5-4B (in-generator)** | **1.00** | **1.00** | **₹0** | **1.00** | **1.00** | **0.00** |
| **Tuned Qwen3.5-4B (adversarial)** | **0.952** | **0.988** | **₹3.56** | **0.933** | **1.00** | **0.00** |
| **Tuned Qwen3.5-4B (clean control)** | n/a | **1.00** | **₹0** | **1.00** | **1.00** | **0.00** |

**What the result shows:** the tuned model recovers all 20 core six-type findings (F1 0.952), lifts numeric-field F1 from 0.919 to 0.988, exact total from 0.40 to 0.933, cuts rupee MAE from ₹696.37 to ₹3.56, and drops clean false positives from 1.00 to 0.00. The illustrative minimum-wage check is off by default because it false-positives when the prompt omits state/zone/skill. The platform’s 100–0 base-vs-adapted chart is a binary judge result, not the task metric; both are reported in the model card.

## 7. Why it can win

1. **Exact, verifiable labels.** The simulator generates known errors and exact rupee deltas, so every claim can be checked by hand.
2. **A dataset that does not exist.** Public Indian payslip data is employer-side and fragmented; no open employee-side audit dataset exists.
3. **A visceral live demo.** “You were underpaid ₹3,816” is a number a judge can verify by hand.
4. **Real-world impact.** PF/ESI/PT/TDS errors, minimum-wage violations, and delayed wages are common; the Code on Wages universalises rights but enforcement is complaint-driven.
5. **Reproducible.** 2,000-row simulator, deterministic audit, a released LoRA adapter, a public demo, and an eval script.

## 8. Demo

Local rule-engine baseline:

```bash
cd ~/payhaq
source .venv/bin/activate
make demo

# Permanent browser demo (no server): https://payhaq-web.vercel.app/app.html
```

Public demo (permanent): **https://payhaq-web.vercel.app/app.html** — the Python rule engine runs locally in the browser via WebAssembly. Full Gradio demo (temporary share): https://74f1c825d583311576.gradio.live.

The permanent browser demo covers the same deterministic audit and findings table. The full Gradio demo adds:

- pick a sample or paste a payslip,
- findings table + total + citations,
- “ask HR” letter,
- evidence-pack download,
- tax-break leads (PF/80C, TDS reconciliation, NPS visibility),
- local **Rules / Tuned Qwen3.5-4B** extractor toggle,
- PII redaction,
- English/हिंदी summary toggle.

## 9. Open release

- Hugging Face: https://huggingface.co/j4yop/payhaq-audit-4b
- Kaggle: pending keys; GitHub mirror: https://github.com/j4yop/payhaq/releases/tag/v0.1.0
- Browser demo: https://payhaq-web.vercel.app/app.html
- Video: https://github.com/j4yop/payhaq/releases/download/v0.1.0/payhaq-demo.mp4
- GitHub: https://github.com/j4yop/payhaq
- Demo video: `artifacts/payhaq-demo.mp4` (GitHub release asset)

## 10. Demo video

**Cut:** 34.6 seconds, 1280×800, voiceover (Tara, en-IN). The file is
`artifacts/video/payhaq-demo.mp4`; upload it as a GitHub release asset or a
public video link at submission.

| Time | Shot | Voiceover |
|---|---|---|
| 0–3s | Title: **PayHaq — Your payslip owes you.** | — |
| 3–10s | PF-error sample; total **₹3,816.00** | “Indian payslips are hard to verify. PF on the wrong base. ESI above the ceiling. Overtime at one times.” |
| 10–16s | Findings table: expected ₹3,000, actual ₹6,816, rule citation | “PayHaq reads the payslip, extracts every line, and audits it against the Karnataka rule pack. Here, PF was charged on the wrong base.” |
| 16–22s | Ask-HR letter + evidence pack | “Three thousand eight hundred sixteen rupees owed, with the exact rule. Download the evidence pack, and the ask-HR letter.” |
| 22–28s | Clean sample + **हिंदी**; no findings | “Switch to Hindi, and a clean payslip reports no findings.” |
| 31.6–34.6s | End card: **Every rupee, your right.** | “PayHaq. Every rupee, your right.” |

The full script and the recording tool are in `scripts/record_demo.mjs`.

## 11. HackCulture fields

| Field | Value |
|---|---|
| Briefly describe your idea | §2–§7 above |
| Kaggle link | Pending keys; GitHub release mirror |
| Hugging Face link | https://huggingface.co/j4yop/payhaq-audit-4b |
| GitHub | https://github.com/j4yop/payhaq |
| Social links | Optional; not used |
| Additional URL | https://payhaq-web.vercel.app/app.html |

## 12. Pre-submit checklist

- [x] Tuned eval table filled.
- [x] HF model card public, weights available.
- [ ] Kaggle model/dataset public.
- [x] Browser demo public and tested logged out.
- [x] Demo video produced (34.6 s) and attached to the GitHub release.
- [x] Idea description final; out-of-generator gap reported.
- [x] No secrets, real payslips, or unredacted PII in the repo.
- [ ] Submitted by **16 December 2026**.

## 13. Disclaimer

PayHaq is an audit assistant, not a law firm, payroll processor, or tax adviser. The rule pack is Karnataka-first and date-versioned. Verify the current notification before making a claim. The demo uses synthetic samples.
