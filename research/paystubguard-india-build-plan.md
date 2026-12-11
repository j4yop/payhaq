# PayHaq — 7-Day Build Plan (India)

**Project name:** PayHaq (formerly PayStubGuard India)
**Tagline:** *Your payslip owes you.*
**One-liner:** Upload an Indian payslip; get a line-by-line audit that finds underpayment, shows the exact rupee delta, cites the Indian wage rule, and drafts an “ask HR” letter.

**Beachhead:** Karnataka (Bengaluru), one state, 10–12 error types. Expand to Maharashtra/Delhi after submission.
**Currency:** INR, Indian digit grouping (₹1,23,456.78), monthly pay period, financial year April–March.
**Languages:** English + Hindi (Adaption Expand); Kannada later.

---

## 1. Why India is a strong pivot

| Factor | Why it helps |
|---|---|
| **Local relevance** | HackCulture is India-based; the judges and community understand the problem immediately. |
| **User scale** | India has a huge salaried and wage workforce; the Code on Wages universalises minimum wages and timely payment. |
| **Legal clarity** | The four Labour Codes took effect **21 November 2025**; the Code on Wages (Central) Rules were notified **8 May 2026**. The rules are public and citable. |
| **Underserved** | Payroll software is employer-side; employees have almost no tool to audit their own payslip. |
| **Adaption fit** | Uses Forge (payslip documents), Blueprint (audit tone), Expand (Hindi), Invent (edge cases), AutoScientist (SFT), Visualize (error coverage). |
| **Hackathon fit** | Exact rupee labels, a live demo, a real low-wage user, and an open-weight release. |

**The core idea does not change.** The model extracts fields and localizes errors; a deterministic Indian payroll calculator verifies the math; the output cites the rule. Only the rule pack and data change.

---

## 2. Legal framework (current as of 9 December 2026)

India replaced 29 central labour laws with four Labour Codes, effective **21 November 2025**:

- **Code on Wages, 2019** — subsumes the Payment of Wages Act 1936, Minimum Wages Act 1948, Payment of Bonus Act 1965, and Equal Remuneration Act 1976. Covers minimum wages, timely payment, wage slips, deductions, overtime, bonus.
- **Code on Social Security, 2020** — subsumes the EPF Act 1952, ESI Act 1948, Payment of Gratuity Act 1972, Maternity Benefit Act 1961, and others.
- **Industrial Relations Code, 2020**.
- **Occupational Safety, Health and Working Conditions Code, 2020**.

The **Code on Wages (Central) Rules, 2026** were notified on **8 May 2026**. They prescribe **Form V** for wage slips under Section 50(3) read with Rule 52. States are notifying their own rules through 2026; until a state notifies, its earlier labour laws continue to apply in the relevant areas.

**Karnataka-specific anchors:**

- **Karnataka Shops and Commercial Establishments Act, 1961** (amended 2026): 9 hours/day, 48 hours/week; overtime at **twice the ordinary rate**; total work including overtime up to 10 hours/day; no more than 50 overtime hours in any 3 months.
- **Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976**: professional tax follows the work state, not the registered office. Current slabs: up to ₹24,999/month — nil; ₹25,000/month and above — ₹200/month, ₹300 in February; annual maximum ₹2,500.
- **Karnataka Labour Welfare Fund**: employee ₹50/year, employer ₹100/year, due 15 January; coverage threshold reduced to establishments with 10+ employees from 7 January 2026.
- **Karnataka minimum wages**: revised by notification dated **22 May 2026** for 81 scheduled employments, with 3 zones. Encode the exact rate for the chosen scheduled employment and zone; do not hardcode a single “Karnataka minimum wage.”
- **Income-tax Act, 2025**: salary TDS under Section 392 (formerly Section 192), based on projected annual income and the old/new regime.
- **Digital Personal Data Protection Act, 2023**: applies to any real payslip data; use synthetic data in the demo and redact PII in the product.

**Important:** do not cite the old Payment of Wages Act or Minimum Wages Act as the primary law in the product. Cite the Code on Wages 2019 and the applicable state rules. Mention the old acts only as “subsumed by” history.

---

## 3. The Indian payslip

### 3.1 Mandatory fields (Form V, Rule 52)

- Establishment name and address
- Date of issue; wage period
- Employee name; father’s/mother’s/spouse’s name; designation
- UAN; bank account number (masked)
- Wage period; attendance/work done; paid days; loss-of-pay days
- Rate of wages: basic, DA, allowances
- Overtime wages (with hours)
- Gross wages
- Deductions: PF, ESI, professional tax, TDS, other
- Net wages
- Signature of employer/representative

### 3.2 Typical earnings

| Component | Notes |
|---|---|
| Basic salary | Core; PF is calculated on basic + DA |
| Dearness allowance (DA) | Counts with basic for PF |
| House rent allowance (HRA) | Partly exempt under the old tax regime if rent is paid |
| Special allowance | Usually fully taxable; counts as wages for PF/ESI unless excluded |
| Conveyance | Usually fully taxable |
| Overtime | Show hours and amount; paid at twice the ordinary rate where applicable |
| Bonus/incentive | Statutory bonus or performance pay |
| Arrears | Name the month and reason |

### 3.3 Typical deductions

| Deduction | Rule of thumb (verify current notifications) |
|---|---|
| Employee PF | 12% of basic + DA, capped at ₹25,000/month from 17 Sep 2026 (₹15,000 before); higher wages optional with both sides’ consent |
| Employee ESI | 0.75% of gross wages where gross ≤ ₹21,000/month (₹25,000 for persons with disability) |
| Professional tax | State slab; Karnataka ₹200/month, ₹300 in February, only at ₹25,000+ |
| TDS | Section 392, Income-tax Act 2025; projected annual income and regime |
| Labour Welfare Fund | Karnataka ₹50/year employee; employer ₹100/year |
| Loan/advance recovery | As per policy; must be authorised |
| Other deductions | Canteen, transport, fines; must be permitted by law/policy and within limits |

**Employer contributions** (PF 12%, ESI 3.25%) are not employee deductions; show them separately.

---

## 4. Error taxonomy (India, v1)

Use 12 error types, each with an exact rupee delta and a legal anchor. Start with the first 10; add 11–12 if time permits.

| # | Error type | What the simulator mutates | Legal anchor |
|---|---|---|---|
| 1 | PF on wrong base | Calculate PF on gross instead of basic + DA | Code on Social Security 2020; EPF Scheme |
| 2 | PF ceiling ignored | Deduct 12% on full basic above ₹25,000 without consent | EPF wage ceiling notification (₹25,000 from 17 Sep 2026) |
| 3 | ESI wrongly deducted | Deduct ESI when gross > ₹21,000, or use the wrong rate | Code on Social Security 2020; ESI rules |
| 4 | Professional tax wrong | Wrong slab, wrong state, or PT deducted in a no-PT state | Karnataka PT Act 1976; state-specific |
| 5 | TDS wrong | Wrong regime/slab/projection, or missing TDS | Income-tax Act 2025, Section 392 |
| 6 | Minimum wage violation | Pay below the notified rate for the scheduled employment/zone/skill | Code on Wages 2019; Karnataka notification dated 22 May 2026 |
| 7 | Overtime not 2× | Pay straight time or 1.5× for overtime | Code on Wages 2019; Karnataka Shops Act 1961 |
| 8 | Basic/DA below 50% of wages | Structure basic at 30% and allowances at 70% to reduce PF/gratuity | Code on Wages 2019 wage definition (excluded components >50%) |
| 9 | Unauthorised deduction | Deduct uniform, tools, security deposit, or excessive fines | Code on Wages 2019, deduction provisions |
| 10 | Delayed wages / payday violation | Pay after the prescribed date or withhold final pay | Code on Wages 2019; state rules |
| 11 | Bonus/gratuity error | Wrong statutory bonus (8.33% minimum, ₹21,000 wage ceiling) or gratuity base | Code on Wages 2019; Code on Social Security 2020 |
| 12 | Form V content violation | Missing UAN, bank account, OT hours, rates, or net pay | Code on Wages (Central) Rules 2026, Form V |

**Out of scope for v1:** equal remuneration, maternity benefit, POSH, contract labour, gig-platform pay, multi-state PT, and tax planning. Mention them as limitations.

---

## 5. Simulator and dataset

### 5.1 Simulator

Build a Python payroll simulator for Karnataka:

- **Employee profile:** monthly gross (₹15,000–₹1,00,000), basic/DA share, HRA, special allowance, conveyance, state (Karnataka), scheduled employment, zone, skill category, PF/ESI eligibility, PT slab, TDS regime, bonus, gratuity eligibility.
- **Attendance:** days in month, paid days, LOP days, overtime hours, shift/weekly hours.
- **Calculator:** PF (12% of basic + DA, capped at ₹25,000), ESI (0.75% if gross ≤ ₹21,000), Karnataka PT (₹0 below ₹25,000; ₹200/month + ₹300 in February at ₹25,000+), TDS (documented approximation), LWF (₹50/year), minimum wage check, overtime 2×, bonus, gratuity, net pay.
- **Error injector:** 0–3 errors per payslip; exact expected/actual/delta labels.
- **Renderer:** 3 Indian payslip templates (Zoho/Keka/greytHR-like, Tally-like, generic) as text + PDF; randomize fonts, spacing, field order; English and Hindi.

### 5.2 Splits

| Split | Rows | Purpose |
|---|---:|---|
| Train | 2,000 | SFT |
| Dev | 250 | Error analysis |
| Test (in-generator) | 250 | Held-out |
| Test (out-of-generator) | 30 | Real/redacted or independent generator |
| Clean control | 200 | False positives |
| Hindi sample | 300–500 | Expand; bilingual demo |

### 5.3 Data quality

- Deterministic labels only; no LLM-as-judge.
- Validate the calculator against 20 hand-computed payslips and the official Karnataka PT/PF/ESI examples.
- Use Invent a Dataset only for edge-case augmentation; the ground truth comes from the simulator.
- Use Blueprint to enforce: “Show the math. Cite the section. Never invent a number. If the payslip is clean, say clean.”
- Use Visualize to check error-type coverage, clean/error balance, and template leakage.

---

## 6. Training and evaluation

### 6.1 Model

| Setting | Choice |
|---|---|
| Base model | `Qwen/Qwen3.5-4B` or `google/gemma-3-4b-it` |
| Method | SFT (`training_method="instruction"`) |
| Rows | 2,000 |
| Iterations | 2 |
| Target win rate | 0.70 |
| DPO | No — 12,000 pairs is out of budget |
| Credits | ≤ 600 training; ≥ 300 buffer |

### 6.2 Metrics

- Finding micro/macro-F1
- Error-type accuracy
- INR MAE and exact total match
- JSON validity
- False positives per clean payslip (< 0.2)
- Citation accuracy
- Out-of-generator gap
- Hindi evaluation (same metrics on the Hindi sample)

### 6.3 Baselines

- Base model, same prompt
- Base + chain-of-thought
- **Base + Indian payroll calculator** (the strongest)
- Deterministic rules engine (upper bound)

### 6.4 Smoke test

Run the base model on 50 payslips (25 error, 25 clean). If base F1 > 0.50, harden the task (multi-error, noisy layouts, ambiguous LOP). If tuned F1 < 0.30 after iteration 2, narrow to the top 3 error types or pivot to IEP Goal Compiler.

**The non-negotiable:** 30 out-of-generator payslips; report the gap. If the gap is > 20 points, the model is memorizing the renderer.

---

## 7. Live demo

**Stack:** Gradio on Hugging Face Spaces.

**Flow:**
1. Pick a sample: “Clean payslip”, “PF error”, “PT error”, “Overtime error”, or upload your own.
2. Extracted fields appear in an editable table.
3. The audit shows total underpayment (big rupee figure), findings table, highlighted source lines, and the “ask HR” letter.
4. “Show the math” toggle; English/Hindi toggle.
5. PII redaction mode; clean-stub verification.

**Reliability:** pre-load 3 sample payslips; cache outputs; paste-text fallback.

---

## 8. Seven-day plan

| Day | Work | Deliverable |
|---|---|---|
| **D1 (Dec 10)** | Freeze Karnataka scope and 10 error types; build payroll calculator; 20 gold payslips; base smoke test. | Calculator v1, 20 gold rows, base F1 |
| **D2 (Dec 11)** | 2,000 rows + 3 templates + 30 out-of-generator + Hindi sample; upload to Adaption; Visualize. | Dataset + coverage report |
| **D3 (Dec 12)** | First AutoScientist run (2,000 rows, 4B LoRA, 2 iterations); eval harness. | Run 1 + eval |
| **D4 (Dec 13)** | Error analysis; add weak error types; second run if needed; out-of-generator eval. | Run 2 + eval table |
| **D5 (Dec 14)** | Gradio demo + samples + Hindi toggle + evidence pack + privacy mode; model card. | Live demo |
| **D6 (Dec 15)** | Publish HF + Kaggle; logged-out test; 90-sec video; idea description; stack evidence. | Public release |
| **D7 (Dec 16)** | Buffer; final QA; submit early. | Submission |

**Submit by 16 Dec.** The window closes 17 Dec 2026, 11:59 PM IST.

---

## 9. Credit budget

| Item | Estimate |
|---|---:|
| Dataset creation/adaptation | 50–100 |
| AutoScientist run 1 (2 iterations) | 250–400 |
| AutoScientist run 2 (if needed) | 150–250 |
| Buffer | 300+ |
| **Total** | **≤ 1,250** |

---

## 10. Market and use cases

**Users:** Indian salaried workers, especially low-wage and blue-collar workers; labour unions; legal aid/NGOs; state labour departments; SMBs that want a payroll compliance check.

**Why it matters:** PF/ESI/PT/TDS errors are common; minimum wage violations and delayed wages are persistent; employees rarely have the documents or expertise to challenge a payslip. The Code on Wages universalises minimum wages and timely payment, but enforcement is complaint-driven.

**Business model:** B2C freemium; B2B for unions/legal aid; API for fintech/earned-wage platforms; grants from worker-protection funders.

**Competition:** employer-side payroll (Zoho Payroll, RazorpayX Payroll, greytHR, Keka, SalaryBox); tax calculators; legal aid (manual). Gap: employee-side payslip audit.

---

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| State-specific rules | Karnataka only; one scheduled employment/zone; date-versioned rules |
| Labour-code transition | Cite Code on Wages 2019 + Central Rules 2026 + Karnataka rules; verify notifications |
| Minimum wage changes | Encode the 22 May 2026 notification; version the rule pack |
| Informal sector | Start with salaried workers who receive payslips; expand later |
| DPDP/privacy | Synthetic data; PII redaction; no real payslips in the demo |
| Legal advice | “Audit assistant, not legal advice”; human escalation |
| Language diversity | English + Hindi first; Kannada later |
| Payroll formats | 3 templates + out-of-generator; paste-text fallback |
| Base+calculator too strong | Extraction-focused eval; if F1 ≥ 0.75, pivot to IEP |

---

## 12. What changes vs the US plan

| US plan | India plan |
|---|---|
| California Labor Code, FLSA | Code on Wages 2019, Code on Social Security 2020, Karnataka Shops Act 1961 |
| USD, biweekly/semimonthly | INR, monthly, FY April–March |
| Overtime 1.5×/2×, meal/rest premiums | Overtime 2×, PF/ESI/PT/TDS/LWF/minimum wage |
| W-4 withholding, SDI | TDS Section 392, PT state slabs |
| ADP/Gusto/Paychex layouts | Zoho/Keka/greytHR/Tally-like layouts |
| English/Spanish | English/Hindi (Kannada later) |
| Legal aid/worker centers | Unions, legal aid/NGOs, state labour departments |

**What stays:** exact labels, out-of-generator holdout, base+calculator baseline, citations, evidence pack, privacy mode, clean-stub verification, 4B model, 7-day plan.

---

## 13. Submission checklist

- [ ] HF model repo public: LoRA weights, model card, inference example.
- [ ] Kaggle model/dataset public: mirrored weights + dataset + model card.
- [ ] GitHub public: simulator, training/eval scripts, demo, README with reproduction.
- [ ] Idea description: problem, user, baseline, approach, headline result, links.
- [ ] Eval table: base vs tuned, in-generator vs out-of-generator, false positives, INR MAE, Hindi results.
- [ ] Model card: intended use, limitations, training data, eval, license, ethical considerations.
- [ ] Demo live: 3 sample payslips, English/Hindi, logged-out test.
- [ ] 90-second video.
- [ ] Stack evidence: Forge/Blueprint/Invent/Expand/AutoScientist/Visualize screenshots and logs.
- [ ] All links tested logged out.
- [ ] Submitted by 16 Dec.

---

## 14. Optional Tax Saver module (Free From Taxes integration)

**Why it fits now:** PayHaq already reads the payslip's TDS, basic/DA, HRA, PF, professional tax, and net pay. The Free From Taxes catalog (`breaks.json`, 410 entries) covers the other half of the same question: *is the TDS correct, and are you claiming every deduction/exemption/rebate you qualify for?* For a salaried Indian employee, this is the same document and the same moment.

**Boundary:** the core model remains the payslip auditor. The tax catalog is a **rules + retrieval module**, not a second fine-tune. It must not turn the demo into a generic tax chatbot.

### 14.1 Tier 1 — ship in the 7-day build

| Feature | What it does | Data / logic |
|---|---|---|
| **TDS Health Check** | Compare the payslip's monthly TDS with the expected tax under the old and new regimes; flag over/under-deduction | Payslip fields + Income-tax Act 2025, Section 392; deterministic calculator |
| **Tax-Break Finder** | Ask 8–10 questions (rent, 80C, 80D, NPS, home loan, education loan, donations, disability, savings interest); list likely eligible breaks with limits, regime, how/when to claim, and official source | Free From Taxes `breaks.json`, filtered to salaried-relevant categories |
| **Old vs New Regime Comparison** | Show which regime is better for this employee and the break-even deduction amount | Deterministic slab calculator + the catalog's regime labels |
| **Form 124 / Tax Declaration Checklist** | Generate the proofs HR needs: rent receipts, 80C statements, 80D premiums, NPS, home-loan certificate; with deadlines | Catalog `action`/`timing` fields + payroll workflow |
| **Tax Calendar** | Key dates: 31 March investment deadline, Form 130/16, advance tax, ITR filing | Catalog calendar + Income-tax Act 2025 |
| **"Ask HR" TDS letter** | If TDS is wrong or a declaration is missing, draft a correction letter | Template + payslip fields + citations |

### 14.2 Tier 2 — only if the core is on track by D4

| Feature | What it does |
|---|---|
| **Tax-saving what-if** | "If you invest ₹50,000 in NPS, your tax drops by ₹X; if you claim HRA, ₹Y" |
| **Regime break-even alert** | "The new regime is default; the old regime wins if your deductions exceed ₹X" |
| **Payslip-to-Form-16 reconciliation** | Compare YTD TDS/PF/PT on the payslip with Form 130/16 at year-end |
| **Multi-payslip TDS tracker** | Track TDS, PF, PT across months; detect changes |
| **Tax-break eligibility quiz** | A short profile questionnaire → 10–20 likely breaks with citations |
| **"Check regime" flags** | Show entries where the law is ambiguous; advise a CA |

### 14.3 Tier 3 — do not build in 7 days

- A chatbot over all 410 tax breaks (becomes a RAG app; dilutes the model story).
- Tax filing or return preparation (the catalog is a reference, not a filing product).
- Business/self-employed, rental, NRI, gifts/inheritance, or equity tax planning.
- Personalized tax advice or guarantees.

### 14.4 Technical integration

1. **Ingest** `breaks.json` from Free From Taxes; filter to salaried-relevant categories: `salary`, `investing`, `retirement`, `health`, `home`, `family`, `planning`.
2. **Normalize** the fields: `id`, `title`, `category`, `regime`, `section`, `amount`, `summary`, `eligibility`, `action`, `timing`, `sources`, `situations`.
3. **Eligibility engine:** 8–10 questions mapped to `situations` and simple income/expense thresholds. Use rules, not the model, for eligibility.
4. **Payslip mapping:** extract basic, DA, HRA, special allowance, PF, PT, TDS, net pay; feed the tax calculator.
5. **Model role:** extract payslip fields and generate the narrative; do not let the model invent tax law. The catalog and calculator provide the facts.
6. **Citations:** every tax break links to its `sources` (Income-tax Act 2025, Finance Act 2026, CBDT rules). Add a "show the law" drawer.
7. **UI:** tabs — **Payslip Audit** | **Tax Saver** | **Evidence Pack**. The tax tab is optional; the core audit works without it.
8. **Disclaimer:** "Estimate only, not tax advice; verify with a CA or the official portal."

### 14.5 Data source and attribution

- Use the Free From Taxes catalog's `breaks.json` / `breaks.md` (the site explicitly provides them "for your agent").
- Attribute Free From Taxes and link to the official gazette sources for each break.
- Do not copy the catalog wholesale into the model; use it as a rules/retrieval source.
- Tax year: 2026–27 (1 April 2026 – 31 March 2027), matching the payslip period.

### 14.6 Scope guardrails

- **Salaried employees only** for v1; no business, rental, NRI, or capital-gains planning.
- **Karnataka payslips** for the audit; the tax module is central (India-wide), but the demo uses Karnataka.
- **20–30 tax breaks** in the demo, not 410; the full catalog is a searchable reference, not a model input.
- **No filing, no guarantees, no personalized advice.**
- **Synthetic profiles** in the demo; PII redaction in the product.

### 14.7 Score impact (estimated)

| Dimension | Without tax module | With bounded tax module |
|---|---:|---:|
| Real-world impact | 8.8 | 9.2 |
| Stack fit | 8.8 | 9.0 |
| Demo experience | 9.2 | 9.4 |
| Defensibility | 8.8 | 9.0 |
| 7-day feasibility | 8.2 | 7.4 |
| Credit efficiency | 8.0 | 7.8 |
| **Total** | **~69.8** | **~70.4** |

The gain is small because the feasibility hit offsets the impact gain. **Build the core audit first; add the Tax Saver tab only if D1–D3 are on schedule.** If the core slips, ship the audit and list the tax module as a roadmap item.

### 14.8 Revised 7-day plan with the tax module

| Day | Core audit | Tax module (only if on track) |
|---|---|---|
| D1 | Calculator + 20 gold payslips + base smoke test | — |
| D2 | 2,000 rows + out-of-generator + Hindi sample | Ingest `breaks.json`; filter to salaried categories |
| D3 | First AutoScientist run + eval harness | Eligibility questions + tax calculator |
| D4 | Second run + error analysis | TDS Health Check + regime comparison |
| D5 | Demo + model card | Tax Saver tab + Form 124 checklist + citations |
| D6 | HF/Kaggle + video | Tax calendar + Ask-HR letter |
| D7 | Buffer + submit | Freeze; no new features |
