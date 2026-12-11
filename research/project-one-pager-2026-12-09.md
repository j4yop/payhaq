# PayHaq — Adaptive Intelligence Challenge 2026

**Project name:** PayHaq (6 letters)
**Tagline:** *Your payslip owes you.*
**Hindi:** *Aapka payslip, aapka haq.*
**Kannada:** *Nimma sembalada hakku.* (ನಿಮ್ಮ ಸಂಬಳದ ಹಕ್ಕು)

**One-liner:** Upload an Indian payslip; PayHaq audits PF, ESI, professional tax, TDS, minimum wage, overtime, and missed tax breaks — and returns the exact rupees owed, the law that applies, and an “ask HR” letter.

**Status:** India edition, Karnataka beachhead, INR, English/Hindi. The US/California plan is superseded.

---

## The problem

Indian payslips are hard to verify. Workers cannot easily check whether PF was calculated on the right base, whether ESI should have been deducted, whether professional tax used the correct state slab, whether TDS matches the chosen regime, whether overtime was paid at twice the ordinary rate, or whether the basic/DA structure complies with the Code on Wages.

Payroll software is built for employers. Employees have almost no tool to audit their own payslip. Legal aid is manual and underfunded.

## The solution

PayHaq reads the payslip, extracts every line, and checks it against the applicable Indian rules:

- PF: 12% of basic + DA, capped at ₹25,000/month from 17 Sep 2026.
- ESI: 0.75% employee, 3.25% employer, only where gross ≤ ₹21,000.
- Professional tax: Karnataka ₹200/month, ₹300 in February, only at ₹25,000+.
- TDS: Section 392, Income-tax Act 2025, old/new regime.
- Minimum wage: Karnataka’s 22 May 2026 notification, by scheduled employment/zone.
- Overtime: twice the ordinary rate; Karnataka Shops Act limits.
- Form V: the mandatory wage-slip fields under Rule 52.
- Tax breaks: 80C, 80D, HRA, NPS, home loan, 80TTA/80TTB, 80E, 80G, 80DD/80U.

The model extracts fields and localizes errors; a deterministic Indian payroll calculator verifies the math; the output cites the section. Clean payslips return **clean**.

## Why it wins

1. **Exact, verifiable labels.** A payroll simulator generates payslips with known errors and exact rupee deltas — the CashSage/PolyChart pattern Adaption’s judges have rewarded.
2. **A dataset that does not exist.** Public Indian payslip data is employer-side and fragmented; no open employee-side audit dataset exists.
3. **A visceral live demo.** “You were underpaid ₹4,250” is a number a judge can verify by hand.
4. **Real-world impact.** PF/ESI/PT/TDS errors, minimum-wage violations, and delayed wages are common; the Code on Wages universalises rights but enforcement is complaint-driven.
5. **7-day feasible.** 4B LoRA SFT, 2,000 rows, two iterations, one Gradio demo, one HF/Kaggle release.

## The winning edge

- **Out-of-generator holdout:** 30 real/redacted or independently generated payslips; report the gap.
- **Base + calculator baseline:** if the base model with a Python calculator already wins, the fine-tune is decorative — pivot.
- **Hindi via Expand:** 20–30% of data + the letter; English/Hindi demo toggle.
- **Citations:** every finding links to the exact Code on Wages / Social Security / Karnataka rule.
- **Evidence pack:** audit + citations + demand letter + deadline.
- **Privacy:** PII redaction, synthetic demo data, “not legal advice.”

## The 7-day plan

| Day | Work |
|---|---|
| D1 | Freeze Karnataka + 10 error types; build payroll calculator; 20 gold payslips; base smoke test. |
| D2 | 2,000 rows + 3 templates + 30 out-of-generator + Hindi sample; upload; Visualize. |
| D3 | First AutoScientist run (2,000 rows, 4B LoRA, 2 iterations); eval harness. |
| D4 | Error analysis; second run if needed; out-of-generator eval. |
| D5 | Gradio demo + samples + Hindi toggle + evidence pack + privacy mode; model card. |
| D6 | HF + Kaggle release; 90-second video; stack evidence. |
| D7 | Buffer; submit by **16 Dec**. |

Full plan: [`paystubguard-india-build-plan.md`](./paystubguard-india-build-plan.md)

## The name

**PayHaq** won all five naming-council votes (mean 62.8/80). “Pay” + “haq” (right), with the Kannada cognate **hakku** (right). The tagline is *Your payslip owes you.*

Caveat: an existing Nigerian fintech, PayHaq Technologies Limited (Dashi), uses the name; `@payhaq` social handles are taken; “PayHaq” can sound like “pay hack.” Mitigations: `payhaq.in` / `payhaq.app` are free; use `@payhaqindia` / `@getpayhaq`; spell **H-A-Q**; do an Indian trademark check before a real launch. Clean-namespace fallback: **Payak**.

Full naming record: [`naming-decision.md`](./naming-decision.md)

## Files

| File | What it is |
|---|---|
| [`paystubguard-india-build-plan.md`](./paystubguard-india-build-plan.md) | **Active 7-day build plan** (India, Karnataka, INR, English/Hindi) |
| [`adaptive-intelligence-challenge-2026-winning-project.md`](./adaptive-intelligence-challenge-2026-winning-project.md) | Full research report, 8 ideas, council verdict, market evidence |
| [`council-report-2026-12-09.html`](./council-report-2026-12-09.html) | Visual council report |
| [`council-transcript-2026-12-09.md`](./council-transcript-2026-12-09.md) | Full advisor + peer-review transcript |
| [`ideas-dossier.md`](./ideas-dossier.md) | Eight idea specs and scoring rubric |
| [`paystubguard-build-plan.md`](./paystubguard-build-plan.md) | US/California plan (superseded; architecture reference) |
| [`naming-decision.md`](./naming-decision.md) | Naming council, scores, conflict checks, brand kit |

## Immediate next actions

1. Confirm HackCulture registration and Adaption credits (1,000 + 250).
2. Freeze the Karnataka scope and 10-error taxonomy.
3. Build the payroll calculator and 20 gold payslips.
4. Run the base-model smoke test on 50 payslips.
5. If the base + calculator F1 is ≥ 0.75, pivot to the IEP Goal Compiler; otherwise start the first AutoScientist run by D3.

**Submit by 16 December 2026** — the window closes 17 December at 11:59 PM IST.
