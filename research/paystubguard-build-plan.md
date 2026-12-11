# PayStubGuard — 7-Day Build Plan (US/California — SUPERSEDED)

> **Superseded 9 December 2026 by the India edition:** `paystubguard-india-build-plan.md`.
> The US plan is retained as the architecture reference. The active build uses Indian wage law, INR, Karnataka, and English/Hindi.

**Working title:** PayStubGuard
**One-liner:** Upload a pay stub; get a line-by-line audit that finds underpayment, shows the exact dollar delta, and cites the rule — with a ready-to-send "ask HR" letter.

**Scope for the hackathon:** California hourly workers, federal FLSA + California Labor Code + IWC Wage Orders. No other states until after submission.

---

## 1. Why this can win

| Judging criterion | How PayStubGuard satisfies it |
|---|---|
| **Measurable improvement over baseline** | Exact-label task: error type + dollar delta. Base vs tuned on 250 held-out stubs and 30 out-of-generator stubs. Report F1, type accuracy, dollar MAE, JSON validity, and false positives on clean stubs. |
| **Dataset quality/originality** | A payroll simulator that generates pay stubs with *known* errors and *exact* dollar labels. No public dataset like this exists. It is jurisdiction-parameterized: each new state is a config file. |
| **Real-world applicability/impact** | 40% of US workers report a payroll error in the past year; 82M workers affected; ~$7B/year in employer penalties. Existing AI tools detect *fake* pay stubs for landlords/lenders — not *underpayment* for workers. |
| **Technical implementation + stack** | Adaptive Data (Invent a Dataset / Forge for pay-stub documents, Blueprint for audit tone), AutoScientist (SFT, 2 iterations, 4B LoRA), Visualize (error-type coverage and gaps). |
| **Open release quality** | HF model card + LoRA weights, Kaggle model/dataset mirror, GitHub with simulator, eval harness, demo, and a one-command reproduction. |

**The demo moment:** a judge uploads a sample pay stub (or pastes text), sees "you were underpaid **$412.50**" with the exact line highlighted, the overtime rule cited, and a letter they could send to HR. They can verify the math by hand in 30 seconds.

---

## 2. The task

**Input:** pay stub text or PDF + pay period + state (default CA).
**Output:** a JSON audit:

```json
{
  "employee": {"name": "...", "employer": "...", "pay_period": "2026-11-01/2026-11-15"},
  "extracted": {
    "regular_hours": 72, "ot_hours": 8, "regular_rate": 25.00,
    "gross": 2200.00, "net": 1741.32,
    "deductions": [{"label": "Federal Income Tax", "amount": 198.40}, ...]
  },
  "findings": [
    {
      "error_type": "overtime_rate_excludes_bonus",
      "expected": 318.75,
      "actual": 300.00,
      "delta": 18.75,
      "rule": "29 CFR 778.109; CA Labor Code 510",
      "evidence": "Regular rate should include the $50 non-discretionary bonus.",
      "confidence": 0.93
    }
  ],
  "total_underpayment": 412.50,
  "clean": false,
  "letter": "Dear Payroll, ..."
}
```

**Clean stubs must return `clean: true` and zero findings.** False positives are a scored failure mode.

---

## 3. Error taxonomy (California)

Generate both single-error and multi-error stubs. Each error has an exact label and dollar delta.

| # | Error type | What the simulator mutates | Rule anchor |
|---|---|---|---|
| 1 | Overtime not paid at 1.5× | Pay straight time for daily hours > 8 or weekly > 40 | CA Labor Code 510; FLSA 29 USC 207 |
| 2 | Double-time not paid at 2× | Pay 1.5× for daily hours > 12 | CA Labor Code 510 |
| 3 | Regular rate excludes bonus/differential | Calculate OT on base rate only | 29 CFR 778.109; CA DLSE |
| 4 | Missed meal premium | Omit the 1-hour premium when the meal was late/missed | CA Labor Code 226.7; IWC Wage Order |
| 5 | Missed rest premium | Omit the 1-hour premium per workday | CA Labor Code 226.7 |
| 6 | Unauthorized deduction | Deduct uniform/cash-shortage/tool cost | CA Labor Code 221, 224 |
| 7 | Incorrect tax withholding | Use wrong federal/state table or SDI rate | IRS Pub 15; CA EDD |
| 7b | Missing/incorrect SDI or local tax | Omit SDI or use the wrong rate | CA EDD; local ordinances |
| 8 | Rounding / off-the-clock | Round hours down or omit minutes | CA Labor Code 204; FLSA |
| 9 | Pay-stub content violation | Omit legal entity name/address, hours at each rate, or pay period dates | CA Labor Code 226(a) |
| 10 | Duplicate deduction | Deduct the same item twice | Payroll arithmetic |
| 11 | Seventh-day overtime | Omit 1.5× for the seventh consecutive workday | CA Labor Code 510 |
| 12 | Wrong net pay | Arithmetic error in gross-to-net | Payroll arithmetic |

**Out of scope for v1:** exempt/non-exempt misclassification, multi-state reciprocity, tipped wages, union contracts. Mention as limitations.

---

## 4. Dataset generation

### 4.1 Simulator

Build a Python payroll simulator with:

- **Employee profiles:** hourly rate ($15–$60), filing status, allowances, pre-tax deductions (401k, health), post-tax deductions (garnishments), bonus/shift differential.
- **Time entries:** daily hours for 7 days, meal/rest break records, overtime, seventh-day work.
- **Payroll calculator:** federal FLSA + California daily/weekly overtime, double time, meal/rest premiums, regular rate, withholding (approximate), SDI, net pay.
- **Error injector:** choose 0–3 errors, mutate the stub fields, and record the exact expected/actual/delta.
- **Renderer:** 3 pay-stub templates (ADP-like, Gusto-like, generic) as text + PDF; randomize fonts, spacing, and field order to prevent layout shortcuts.

### 4.2 Splits

| Split | Rows | Purpose |
|---|---:|---|
| Train | 2,000 | SFT |
| Dev | 250 | Error analysis / iteration |
| Test (in-generator) | 250 | Held-out, same generator |
| Test (out-of-generator) | 30 | Hand-built or real/anonymized stubs with a different layout; the credibility check |
| Clean control | 200 | Measure false positives |

**Critical:** the out-of-generator set must not be produced by the same renderer. Use real pay stubs (redacted/public samples), manually written stubs, or a second independent template. If the model only works on the simulator, the demo is a parlor trick.

### 4.3 Data quality

- Every row must have a deterministic label. No LLM-as-judge labels.
- Validate the simulator against 20 hand-computed examples and the official FLSA/CA examples.
- Use Adaption **Invent a Dataset** only for augmentation/edge-case prompts; the core labels come from the simulator.
- Use **Blueprint** to enforce: "Show the math. Cite the rule. Never invent a number. If the stub is clean, say clean."
- Use **Visualize** to check error-type coverage, clean/error balance, and template leakage.

**Do not skip withholding errors.** Withholding mistakes are among the most common real payroll errors. Inject them with a documented, simplified federal/state calculator, and validate the calculator against 20 hand-computed examples. A model trained only on "taxes always correct" will confidently call a wrong-tax stub clean — the worst possible demo failure.

### 4.4 Spanish localization (Expand)

California agricultural workers are a large, underserved audience. Use Adaption **Expand** to translate a stratified sample (20–30%) of the training data and the "ask HR" letter into Spanish. Add a Spanish/English toggle to the demo and 30 Spanish pay stubs to the out-of-generator test. This is not decoration: it is a load-bearing use of Expand and a real user segment the judges can see.

---

## 5. Training

| Setting | Choice |
|---|---|
| Base model | `Qwen/Qwen3.5-4B` (reasoning-capable, 1,000-row min, LoRA) or `google/gemma-3-4b-it` |
| Method | SFT (`training_method="instruction"`) |
| Rows | 2,000 (meets 1,000 min; leaves room for augmentation) |
| Iterations | 2 (`max_iterations=2`) |
| Target win rate | 0.70 |
| LoRA | default; rank ≤ 64 |
| Credits | Estimate first; budget ≤ 600 for training; keep ≥ 300 buffer |

**Do not use DPO.** It needs 12,000 preference pairs and would consume the budget.

**Warm start:** no, unless the first run is weak and a second run needs a head start.

---

## 6. Evaluation

### 6.1 Metrics

- **Finding detection:** micro-F1 and macro-F1 over error types.
- **Error-type accuracy:** exact match on the taxonomy label.
- **Dollar accuracy:** MAE and exact-match rate on `total_underpayment`.
- **JSON validity:** parse rate.
- **False positives:** findings per clean stub; target < 0.2.
- **Citation accuracy:** does the cited rule match the error type? (rules-based check)
- **Out-of-generator gap:** test F1 minus out-of-generator F1. If the gap is > 20 points, the model is memorizing the renderer.

### 6.2 Baselines

- Base model, same prompt, same decoding.
- Base model + chain-of-thought prompt.
- **Base model + a Python payroll calculator** (the strongest baseline). If this baseline already hits F1 ≥ 0.75, the fine-tune is decorative and we pivot.
- A deterministic rules engine (the simulator's calculator) as the upper bound. If the rules engine is perfect and the model is far below, the model must learn to *extract* fields and *explain*, not just calculate.

### 6.4 Stack evidence for criteria 4 and 5

Criteria 4 and 5 are easy points that most teams under-document. Budget half a day for them:

- **Forge:** screenshot/log of a pay-stub PDF being extracted into rows.
- **Blueprint:** the exact policy text used for audit tone/safety, and a before/after example.
- **Invent a Dataset:** the prompt and row count used for edge-case augmentation.
- **Expand:** the Spanish translation run and a sample localized audit.
- **AutoScientist:** run configs, iteration count, best win rate, loss curves.
- **Visualize:** two charts (error-type distribution; clean vs error) and one insight that changed the data.
- **Release:** HF model card, Kaggle mirror, GitHub repro script, logged-out link checks.

### 6.3 Smoke test before spending credits

Run the base model on 50 stubs (25 error, 25 clean). If base F1 > 0.50, the task is too easy — make it harder (multi-error stubs, noisier layouts, ambiguous meal records) or pivot to "error repair + letter." If base F1 < 0.10 and tuned F1 < 0.30 after iteration 2, a 4B model cannot do multi-rule reconciliation; abandon or narrow to one error type.

---

## 7. Demo

**Stack:** Gradio on Hugging Face Spaces (free), Python backend.

**Flow:**
1. Judge picks a sample: "Clean stub", "Overtime error", "Meal premium error", or uploads their own.
2. App extracts fields and shows them in an editable table.
3. App runs the tuned model (or a local inference endpoint) and renders:
   - Total underpayment (big number).
   - Findings table with expected/actual/delta/rule.
   - Highlighted source lines.
   - "Ask HR" letter (copyable).
4. A "Show the math" toggle displays the arithmetic.

**Reliability:** If PDF parsing fails, fall back to pasted text. Pre-load 3 sample stubs so the demo never depends on the judge's file. Cache model outputs for the samples so the live demo is instant.

---

## 8. Seven-day schedule

| Day | Work | Deliverable |
|---|---|---|
| **D1 (Dec 10)** | Build payroll simulator + error taxonomy; generate 500 stubs; hand-validate 20; base-model smoke test. | Simulator v1, 500 rows, base F1 |
| **D2 (Dec 11)** | Generate 2,500 rows + 3 templates; build out-of-generator set (30); upload to Adaption; run Visualize. | Dataset + coverage report |
| **D3 (Dec 12)** | First AutoScientist run (2,000 rows, 2 iterations, 4B LoRA); build eval harness. | Run 1 + eval |
| **D4 (Dec 13)** | Error analysis; add data for weak error types; second run if needed; evaluate on out-of-generator. | Run 2 + eval table |
| **D5 (Dec 14)** | Build Gradio demo + 3 sample stubs + letter; model card. | Live demo |
| **D6 (Dec 15)** | Publish HF + Kaggle; test logged out; record 90-sec video; write idea description. | Public release |
| **D7 (Dec 16)** | Buffer; final QA; submit early (do not wait for Dec 17). | Submission |

**Submission window:** Dec 10, 6:00 PM → Dec 17, 11:59 PM IST. Submit by Dec 16.

---

## 9. Credit budget

| Item | Estimate | Notes |
|---|---:|---|
| Dataset creation/adaptation | 50–100 | Use `estimate=True` first |
| AutoScientist run 1 (2 iterations) | 250–400 | 4B LoRA, 2k rows |
| AutoScientist run 2 (if needed) | 150–250 | Only if run 1 is weak |
| Buffer | 300+ | Never spend to zero |
| **Total** | **≤ 1,250** | |

---

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| **Legal-advice framing** | "Audit assistant, not legal advice." Cite official rules; recommend a lawyer for disputes. |
| **Synthetic-to-synthetic overfitting** | 30 out-of-generator stubs; report the gap; include real/anonymized samples if available. |
| **PDF/OCR failure on stage** | Pre-loaded samples + pasted-text fallback; text-based PDFs; cache outputs. |
| **Base model already good** | Smoke test; if F1 > 0.5, harden the task (multi-error, noisy layouts, ambiguous meal records). |
| **Model too weak** | Narrow to the top 3 error types; add chain-of-thought; try Qwen3.5-9B if credits allow. |
| **Withholding errors skipped** | Inject them. Validate the tax calculator against 20 hand-computed examples; include "incorrect withholding" in the eval. |
| **Spanish localization scope creep** | Translate only a stratified 20–30% sample and the letter; add 30 Spanish holdouts; do not build a full Spanish product. |
| **Credits run out** | Estimate every run; 4B model; 2 iterations; no DPO. |
| **Time** | Freeze scope to California; no multi-state; no vision model; no fine-tuning the demo. |
| **CPT/legal licensing** | Avoid CPT/AMA data entirely; use FLSA/CA Labor Code, which are public. |

---

## 11. Submission checklist

- [ ] HF model repo public: LoRA weights, model card, inference example.
- [ ] Kaggle model/dataset public: mirrored weights + dataset + model card.
- [ ] GitHub public: simulator, training/eval scripts, demo, README with reproduction.
- [ ] Idea description: problem, user, baseline, approach, headline result, links.
- [ ] Eval table: base vs tuned, in-generator vs out-of-generator, false positives, dollar MAE.
- [ ] Model card: intended use, limitations, training data, eval, license, ethical considerations.
- [ ] Demo live: 3 sample stubs; logged-out test.
- [ ] 90-second video.
- [ ] All links tested logged out.
- [ ] Submitted by Dec 16.

---

## 12. Why this beats the alternatives

- **vs IEP Goal Compiler:** PayStubGuard has an exact numeric label; IEP quality is rubric-based and vulnerable to a "base model is already good" ceiling.
- **vs MedBill Auditor:** PayStubGuard avoids CPT/AMA licensing and medical-coding complexity; the law is public and the math is simpler.
- **vs SchemeSaathi:** PayStubGuard requires no 2,066-scheme rule extraction; the simulator produces its own ground truth.
- **vs LeaseLens:** PayStubGuard has a dollar delta and a cleaner demo; lease risk is more subjective and has a direct competitor.
- **vs TenderIQ/TrialMatch/TariffLens:** PayStubGuard is feasible solo in 7 days; the others have heavier document/annotation or regulatory burdens.

---

## 13. Score-improvement upgrades (v2)

The council scored PayStubGuard 63.6/80 — the highest in the field, but dragged down by 7-day feasibility (7.0), credit efficiency (7.2), defensibility (7.6), and stack fit (7.8). The fastest way to raise the score is **de-risking execution and deepening evidence**, not adding features.

### 13.1 Must-have upgrades (low effort, high score impact)

| # | Upgrade | Score dimension | Why it matters |
|---|---|---|---|
| 1 | **Deterministic calculator + model extraction** — model extracts fields and localizes errors; calculator verifies arithmetic | Feasibility, credits, defensibility | Answers “isn't this just a calculator?”; narrows the model's job; makes the eval credible |
| 2 | **30 out-of-generator stubs** — real/redacted ADP/Gusto/Paychex/Square samples + an independent generator | Dataset originality, defensibility | Proves the model generalizes beyond the simulator |
| 3 | **Evidence-pack export** — audit + citations + demand letter + filing deadline as a PDF | Impact, demo | A worker can actually use it; not a demo prop |
| 4 | **PII redaction / privacy mode** — redact SSN, bank account, address, employee ID before upload | Trust, defensibility | Real utility; reduces the “upload your sensitive stub” objection |
| 5 | **Abstention + confidence** — say “I need the pay period/employer policy” when the stub is ambiguous | Trust, baseline | Prevents confident false findings; improves false-positive rate |
| 6 | **Spanish toggle + bilingual letter** — Expand on 20–30% of data and the letter | Stack fit, impact | Load-bearing use of Adaption's most distinctive feature |
| 7 | **Citation verification panel** — every finding links to the exact FLSA/CA Labor Code/IWC Wage Order section | Defensibility | Judges can verify the law without trusting the model |
| 8 | **Clean-stub verification** — “your stub looks correct” checklist with the math shown | Trust, demo | Proves the model is not finding errors that are not there |

### 13.2 Should-have upgrades (medium effort)

| # | Upgrade | Score dimension |
|---|---|---|
| 9 | **Multi-stub tracking** — upload 3–6 stubs; detect trends in hours, deductions, overtime | Data, defensibility |
| 10 | **Payday/final-paycheck compliance** — late pay, final paycheck deadlines, waiting-time penalties | Impact |
| 11 | **“What to ask HR” letter with a deadline** — California-specific next steps | Utility, demo |
| 12 | **Legal-aid escalation** — link to a worker center or legal aid; human-in-the-loop | Accountability, trust |
| 13 | **Public benchmark + leaderboard** — 300 labeled stubs, eval harness, leaderboard | Open release, defensibility |

### 13.3 Stretch (do not do in 7 days)

- Multi-state rule packs (Oregon, Washington, New York).
- Small-business payroll audit mode.
- Browser extension or mobile app.
- Real-time ADP/Gusto integration.
- PAGA claim-value estimate (legal risk).

### 13.4 Estimated score movement

| Dimension | Now | Target | Gain |
|---|---:|---:|---:|
| Baseline improvement | 8.8 | 9.0 | +0.2 |
| Dataset originality | 8.4 | 8.8 | +0.4 |
| Real-world impact | 8.2 | 8.8 | +0.6 |
| Stack fit | 7.8 | 8.8 | +1.0 |
| Demo experience | 8.6 | 9.2 | +0.6 |
| 7-day feasibility | 7.0 | 8.2 | +1.2 |
| Credit efficiency | 7.2 | 8.0 | +0.8 |
| Defensibility | 7.6 | 8.8 | +1.2 |
| **Total** | **63.6** | **~69.8** | **+6.2** |

This is an estimate, not a guarantee. The largest gains come from feasibility, credits, and defensibility — the dimensions that are lowest today.

### 13.5 What not to do

- No “chat with your pay stub” gimmick; it dilutes the audit.
- No hardcoded answers for demo samples; judges will upload their own.
- No “AI lawyer” claims; say “audit assistant, not legal advice,” cite the law, escalate to a human.
- No 50-state expansion; California depth beats breadth.
- No vision model or voice interface; text extraction is more reliable in 7 days.
- No blockchain/agents/“AI payroll OS” framing; it does not map to a judging criterion.
