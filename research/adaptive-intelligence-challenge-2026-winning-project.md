# Adaptive Intelligence Challenge 2026 — Winning Project Research & Council Verdict

**Research date:** 9 December 2026
**Submission window:** 10 December 2026, 6:00 PM IST → 17 December 2026, 11:59 PM IST
**Build time remaining:** 7 days (submit by 16 December; do not wait for the 17th)
**Format:** Individual, online, open weights on Kaggle and Hugging Face
**Organizer:** Adaption · **Platform:** HackCulture

> **JURISDICTION UPDATE (9 December 2026):** The active build is the **India edition**, now named **PayHaq** (formerly PayStubGuard India) — Indian wage law, INR, Karnataka beachhead, English/Hindi. The US/California material below is retained as the original research and as the architecture reference; the India-specific rule pack, error taxonomy, payslip schema, and 7-day plan are in **`paystubguard-india-build-plan.md`**. The core idea, model architecture, evaluation design, and release plan are unchanged.

---

## 0. The verdict in one page

**Build PayStubGuard — a pay-stub underpayment auditor for California hourly workers.**

Upload a pay stub. The model extracts every line, reconciles gross-to-net, and returns a structured audit: *"You were underpaid $412.50. Here is the overtime rule, here is the meal-premium rule, here is the math, and here is the letter to send HR."* Clean stubs return **clean** with zero findings.

**Why it wins:**

- **Exact, verifiable labels.** A payroll simulator generates pay stubs with known errors and exact dollar deltas. No LLM-as-judge, no subjective rubric. This is the CashSage/PolyChart pattern that Adaption's judges have already rewarded.
- **A dataset that does not exist.** Public pay-stub datasets are for *fake-stub detection* (landlords, lenders), not *underpayment detection* for workers. The simulator is a jurisdiction-parameterized ground-truth engine.
- **A visceral live demo.** A judge sees a dollar figure they can verify by hand in 30 seconds. That is stronger than a chat interface or a ranked list.
- **Real-world impact.** Industry surveys estimate that 40% of US workers report a payroll error in the past year; 82 million workers have been affected; employers pay ~$7B/year in penalties. The user is low-wage and underserved.
- **7-day feasible.** A 4B LoRA SFT run on 2,000 rows, two iterations, one Gradio demo, one HF/Kaggle release. No DPO, no multi-state, no vision model, no 12,000-row preference set.

**The council vote:** PayStubGuard received **4 of 5 first-place votes** and a mean score of **63.6/80**. IEP Goal Compiler was the consensus second (58.6/80, 2 of 5 second-place votes). SchemeSaathi and TariffLens contested third; MedBill Auditor was close on mean but received no top-three vote.

**The one non-negotiable:** an **out-of-generator holdout set**. Synthetic-to-synthetic evaluation is the fatal flaw in every simulator idea. Build 30 pay stubs with an independent generator or real/redacted samples, evaluate there, and report the gap. If the model only works on your generator, the demo is a parlor trick.

**The pivot trigger:** by the end of Day 2, run the base model **with a Python payroll calculator** on 50 out-of-generator stubs. If that baseline already reaches F1 ≥ 0.75, the fine-tune is decorative — pivot to **IEP Goal Compiler** (spec in §6).

---

## 1. The contest: what actually decides the winner

### 1.1 The hard constraints

| Constraint | Value | Implication |
|---|---|---|
| Timeline | 10–17 Dec 2026 (submission window) | 7 days; submit by 16 Dec |
| Participation | Individual, online | No team; solo build |
| Credits | 1,250 (1,000 + 250) | One or two SFT runs; no DPO |
| SFT minimum | ~1,000 rows | 2,000 rows is the sweet spot |
| DPO minimum | 12,000 preference pairs | Eliminated by budget/time |
| Practical model | 3B–9B (Qwen3.5-4B/9B, Gemma 3 4B, Llama 3.2 3B) | LoRA, deployable, cheap |
| AutoScientist iterations | 1–5 | Use 2 |
| Open weights | Kaggle **and** Hugging Face | Both links are required fields |
| Release artifacts | Model card, docs, reproducibility | Criterion 5 is explicit |
| Live demo | Not formally required, but strongly implied by "real-world applicability" and the user's requirement | Build it; judges must experience it |

**Sources:** HackCulture event page and public event JSON [S1][S2]; Adaption docs [S4][S5][S7].

### 1.2 The five judging criteria (exact text)

> "Submissions will be evaluated on:
> - **Measurable performance improvement** over baseline
> - **Quality and originality** of the adapted training dataset
> - **Real-world applicability** and impact
> - **Technical implementation** and use of Adaptive Data, AutoScientist and Visualize
> - **Open release quality** (model card, documentation, reproducibility) and submission on Kaggle and Hugging Face" [S1]

No weights, no numeric rubric, no fixed benchmark, no named judges, and no AI judging are published [S1][S2]. The practical consequence: **you define the task and the evidence**. A narrow, rigorous case study beats a broad demo.

### 1.3 What the judges can actually verify in 10 minutes

A judge reviewing dozens of submissions will not run your training. They will:

1. Open your Hugging Face model card and Kaggle link.
2. Read your idea description and look at one or two result tables.
3. Try your demo for 60–120 seconds.
4. Look for evidence that you used Forge/Blueprint/Expand/Invent/AutoScientist/Visualize.
5. Check whether the release is usable without you.

This is why the winning idea must have a **10-second "oh" moment** and a **5-minute verification path**. PayStubGuard's dollar figure and model card do both; a generic chatbot does neither.

### 1.4 What has won before

| Winner | Domain | What made it win |
|---|---|---|
| **PolyChart** (1st, Data & Visualization, AutoScientist Challenge 2026) | Chart lie detection | Exact lie-factor labels generated by rendering charts; 200+ fine-tunes; a 20-chart "Deception Atlas"; live demo; "the data nobody else had" [S10] |
| **CashSage-4B** (2nd, Personal Finance) | Money math | 100,000 simulator-generated examples with exact math labels; 1,080 head-to-head; 1.3% → 100% held-out; p=1.2e-178 [S12] |
| **HelaLM** (1st, Language) | Sinhala language | 4B model; 300 blindly judged head-to-head; 92% win rate; open dataset/model/demo [S11] |
| **Scam-risk 4B** (1st) | Scam defense | Local-first for non-technical people; Tiny AutoScientist ablations [S13] |
| **Naos** (nutrition) | Evidence-based nutrition | 1,000 citation-anchored pairs from 710 papers; 65% win rate [S14] |

**The winning pattern:** verifiable labels (simulator, rendering, exact rules) + a dataset that did not exist + a narrow real user + a rigorous held-out evaluation + a live demo + a small deployable model. PayStubGuard follows this pattern more closely than any other candidate.

The official HackCulture launch article makes the same point: *"The judges want a clear, measurable improvement over the base model, so test the base model before you start training"* [S3]. That is the single most actionable sentence in the event materials.

---

## 2. How this research was done

### 2.1 Sources used

- **Primary:** the live HackCulture event page and its public event JSON [S1][S2]; Adaption's documentation [S4]–[S9]; the prior winners' own write-ups [S10]–[S14].
- **Platform research:** Agent Reach for GitHub, Reddit, YouTube, and web search [S26]; Tavily for market/pain-point searches [S27]; the `last30days` engine for a recent-signal scan [S28].
- **Market evidence:** payroll, IEP, medical billing, government schemes, rental law, RFP, clinical trials, and HS classification sources [S15]–[S24].
- **Council:** five independent advisors, anonymous peer review, and a chairman synthesis [S29][S30].

### 2.2 Evidence quality

| Grade | Meaning | Examples |
|---|---|---|
| **A — primary** | Official page/API/docs, winner's own write-up | Event rules, Adaption model limits, PolyChart/CashSage write-ups |
| **B — credible secondary** | Established survey/research/industry report | Remote payroll survey, AMA prior-auth survey, U.S. DOE IDEA counts |
| **C — industry estimate** | Vendor/advocacy estimate, useful for sizing but not proof | "80% of medical bills have errors", "$210B overcharges", "$1.2B HS penalties" |
| **D — anecdotal** | Reddit/HN/social posts | Pain-point color, not core evidence |

The report labels C-grade numbers as estimates. The core argument does not depend on them.

### 2.3 The last30days scan (and its limitation)

The `last30days` engine was run on "payroll errors and pay stub mistakes." It returned **only one Hacker News item** (a payroll-fraud story); Reddit and keyless web search were unreachable in this environment. That is a **coverage limitation, not evidence of no discussion**. The pain-point evidence in this report therefore leans on Agent Reach's Reddit/GitHub/YouTube results and Tavily's market searches, not on the last30days run.

**Social coverage of the challenge itself is thin.** TikTok searches for "Adaption Labs AutoScientist" returned unrelated lab-automation clips and Adaption CTO interviews; YouTube returned no challenge-specific videos. That cuts both ways: fewer copycat submissions to worry about, but no public participant ideas to mine. The research therefore relied on GitHub, Reddit, and the prior winners' own write-ups.

---

## 3. The eight candidate ideas

The shortlist spans document auditing, eligibility reasoning, generation, and classification. Each idea was scored on eight dimensions: baseline-improvement potential, dataset originality, real-world impact, stack fit, demo experience, 7-day feasibility, credit efficiency, and defensibility.

### 3.1 Summary table

| ID | Idea | One-liner | Core label | 7-day feasibility |
|---|---|---|---|---|
| **A** | **PayStubGuard** | Audit a pay stub for underpayment, with exact dollar deltas and legal citations | Exact simulator labels | **High-medium** |
| **B** | **IEP Goal Compiler** | Generate compliant, measurable IEP goals from a psychoeducational evaluation | Rules-based rubric | **High** |
| **C** | **MedBill Auditor** | Find errors in a medical bill and draft a dispute | Exact simulator labels | Medium |
| **D** | **SchemeSaathi** | Match an Indian citizen to eligible government schemes, with citations | Rules-engine labels | Medium |
| **E** | **LeaseLens** | Audit an Indian rental agreement for risky clauses | Annotated clause labels | Medium |
| **F** | **TenderIQ** | Turn an RFP into a compliance matrix and gap list | Annotated requirement labels | Medium-low |
| **G** | **TrialMatch** | Match a patient profile to eligible clinical trials | Criteria-based labels | Medium-low |
| **H** | **TariffLens** | Classify a product into an HS code with duty and rule citations | Official HS codes | Medium |

### 3.2 A — PayStubGuard (recommended)

**User:** hourly workers in California; later, all US states and Spanish-speaking agricultural workers.
**Problem:** payroll errors are endemic. Industry surveys estimate that 40% of workers report an error in the past year; 82 million US employees have been affected; employers pay ~$7B/year in penalties [S15][S16]. Existing AI tools detect *fake* pay stubs for landlords/lenders, not *underpayment* for workers [S25][S26].
**Input:** a pay stub (PDF or pasted text) + pay period + state.
**Output:** a line-by-line audit: extracted fields, expected vs actual, dollar delta, error type, rule citation, confidence, total underpayment, and a short "ask HR" letter. Clean stubs return `clean: true`.
**Why the base model fails:** arithmetic across gross/net/deductions, California daily/weekly overtime, meal/rest premiums, the regular-rate calculation, and layout-heavy pay stubs. A general model hallucinates numbers and misses jurisdiction rules.
**Dataset:** a payroll simulator generates 2,000–3,000 synthetic stubs from known hours, rates, bonuses, deductions, and California rules; inject exact errors (overtime, double time, regular rate, meal/rest premium, unauthorized deduction, withholding, rounding, pay-stub content, duplicate deduction, seventh-day overtime). Every error has an exact label and dollar amount. Add 30 out-of-generator stubs (independent generator or real/redacted) and 200 clean controls.
**Eval:** 250 held-out stubs + 30 out-of-generator; finding F1, error-type accuracy, dollar MAE, exact total match, JSON validity, false positives on clean stubs, citation accuracy. Baselines: base model, base + chain-of-thought, base + Python calculator.
**Demo:** pick a sample or upload a stub → extracted fields → findings table → total underpayment → "ask HR" letter; English/Spanish toggle.
**Stack:** Invent a Dataset / Forge (documents), Blueprint (audit tone/safety), Expand (Spanish), AutoScientist (SFT, 2 iterations), Visualize (error-type coverage).
**Risks:** legal-advice framing; synthetic-to-synthetic overfitting; OCR failure; withholding-table complexity; base+calculator baseline too strong.
**Feasibility:** high-medium. The simulator is the main work; the model and demo are straightforward.

### 3.3 B — IEP Goal Compiler (fallback)

**User:** special-education teachers and case managers in the US.
**Problem:** 8.2 million students are served under IDEA; teachers spend 5–10 hours/week on IEP paperwork; 45 states report special-education teacher shortages [S17][S18]. Goals are often vague or non-measurable, creating compliance risk.
**Input:** a psychoeducational evaluation, present levels, and a student profile.
**Output:** five SMART annual goals, each with baseline, target, condition, measurement method, timeframe, and progress-monitoring plan; aligned to grade-level standards.
**Why the base model fails:** IDEA compliance language, measurability, individualization, and the difference between a goal and an accommodation.
**Dataset:** curate public IEP goal banks (2,000+ goals) and state guidance; annotate each goal for required components; synthesize 1,500 student profiles from public evaluation exemplars. Fine-tune a 4B model to generate goals conditioned on the profile.
**Eval:** 150 held-out profiles; rules-based component completeness, expert rubric 1–5, base vs tuned. Include a **split by district template**, not a random split, to avoid leakage.
**Demo:** paste an evaluation → editable goal table + progress-monitoring plan.
**Stack:** Forge (evaluation documents), Blueprint (IDEA style), Invent a Dataset (profiles), AutoScientist (SFT), Visualize (component gaps).
**Risks:** subjective quality; US-specific; FERPA/privacy; base model ceiling effect; goals are legally enforceable, so "not legal advice" and human review are mandatory.
**Feasibility:** high — text-only, public data, fast generation, easy demo.

### 3.4 C — MedBill Auditor

**User:** insured patients in the US.
**Problem:** up to 80% of medical bills contain an error; an estimated $210B/year in overcharges [S19]. These are industry estimates, not peer-reviewed.
**Input:** an itemized hospital bill or EOB.
**Output:** flagged errors (duplicate, unbundling, upcoding, wrong quantity, balance billing) with CPT/Medicare-rate citations and dollar impact; a dispute letter.
**Why the base model fails:** coding rules, line-item reconciliation, payer-specific allowed amounts.
**Dataset:** 2,000 synthetic itemized bills with injected errors from a billing simulator + CMS fee schedule; exact labels and dollar deltas.
**Eval:** 200 held-out bills; finding F1, dollar accuracy; base vs tuned.
**Demo:** upload a bill → audit table + dispute letter.
**Stack:** Forge, Invent a Dataset, AutoScientist, Visualize.
**Risks:** **CPT is AMA-copyrighted**; a CPT-annotated dataset may not be releasable. Medical-coding complexity, HIPAA, synthetic realism, and the base+calculator baseline. This idea is architecturally dominated by PayStubGuard: same shape, harder rules, softer data rights.
**Feasibility:** medium — 7 days is tight.

### 3.5 D — SchemeSaathi

**User:** Indian citizens, especially rural and low-income households.
**Problem:** 740+ central schemes and thousands of state schemes; studies suggest the average household knows only 2–3 of the 20+ schemes it may qualify for [S20]. Awareness and uptake are low.
**Input:** a structured profile (age, gender, state, income, occupation, caste, land holding, family size, etc.).
**Output:** eligible schemes with the exact eligibility clause, benefit, documents, and application steps; an "almost eligible" list.
**Why the base model fails:** rule intersections, state variations, and citation grounding.
**Dataset:** public 2,066-scheme dataset / myScheme API; extract eligibility rules; synthesize 2,000 profiles with exact labels from a rules engine.
**Eval:** 300 held-out profiles; eligibility F1, citation accuracy; base vs tuned.
**Demo:** fill a profile → ranked schemes + document checklist.
**Stack:** Forge, Blueprint, Expand (Hindi), AutoScientist, Visualize.
**Risks:** rules change; many RAG chatbots exist; benefit/legal advice; data freshness; the model may be a rules engine in costume.
**Feasibility:** medium — rule extraction is the bottleneck.

### 3.6 E — LeaseLens

**User:** Indian tenants.
**Problem:** rental agreements are often landlord-biased; deposit disputes are common; tenants do not know which clauses are unenforceable under the Model Tenancy Act 2021 or state rent acts [S21].
**Input:** a rental agreement.
**Output:** clause-by-clause risk report with exact quotes, risk level, legal citation, and a negotiation email.
**Why the base model fails:** Indian rent law, clause taxonomy, and exact quote grounding.
**Dataset:** public lease templates + Model Tenancy Act/state acts; annotate 1,500 clauses across 10 risk categories.
**Eval:** 200 held-out clauses; clause-classification F1, quote accuracy; base vs tuned.
**Demo:** upload a lease → risk report + negotiation email.
**Stack:** Forge, Blueprint, AutoScientist, Visualize.
**Risks:** legal advice; a competitor (ClauseClear) already exists; data licensing; annotation-heavy.
**Feasibility:** medium.

### 3.7 F — TenderIQ

**User:** SMBs and bid teams responding to RFPs/tenders.
**Problem:** teams spend ~33 hours per RFP response; small teams submit ~79 RFPs/year; missed requirements are costly [S22].
**Input:** an RFP/tender document.
**Output:** requirements matrix (ID, requirement, type, compliance status, evidence/gap, owner) + gap list.
**Why the base model fails:** long-document extraction, requirement classification, compliance reasoning.
**Dataset:** FedProc-Bench, DigiGov RFP dataset, public tenders; annotate 1,500 requirements.
**Eval:** 100 held-out requirements; extraction F1, compliance accuracy.
**Demo:** paste an RFP → matrix + gap list.
**Stack:** Forge, AutoScientist, Visualize.
**Risks:** 30k-token documents, annotation burden, enterprise tools.
**Feasibility:** medium-low.

### 3.8 G — TrialMatch

**User:** patients and oncologists.
**Problem:** ~80% of clinical trials fail to meet enrollment targets; only ~5% of eligible patients are aware of trial options [S23].
**Input:** a synthetic patient profile.
**Output:** eligible trials with criterion-level citations, match score, and "questions for your doctor."
**Why the base model fails:** criteria logic, negation, lab ranges, multi-trial reasoning.
**Dataset:** ClinicalTrials.gov API + synthetic patient profiles; 2,000 labeled eligibility examples.
**Eval:** 200 held-out profiles; eligibility F1.
**Demo:** patient profile → ranked trials with citations.
**Stack:** Forge, AutoScientist, Visualize.
**Risks:** medical harm from a false "eligible"; prior art (TrialGPT); unauditable labels; criteria parsing is a research task.
**Feasibility:** medium-low.

### 3.9 H — TariffLens

**User:** importers, exporters, customs brokers.
**Problem:** HS misclassification costs an estimated $1.2B/year in penalties and corrected duties; 35% of import seizures are linked to classification errors [S24].
**Input:** a product description and attributes.
**Output:** HS code (6/10-digit), duty rate, rule citation, and top-3 alternatives with reasoning.
**Why the base model fails:** hierarchical tariff rules, 10-digit codes, product ambiguity.
**Dataset:** public HS datasets (142k-row HSClassify micro, 1M-row product descriptions, HSCodeComp); 2,000 training examples with exact codes.
**Eval:** 300 held-out products; top-1/top-3 accuracy, chapter accuracy.
**Demo:** product description → code + duty + explanation.
**Stack:** Forge, AutoScientist, Visualize.
**Risks:** large label space; niche audience; abundant public data hurts "dataset originality"; base models already decent.
**Feasibility:** medium.

---

## 4. Council deliberation

### 4.1 The five lenses

| Advisor | Lens | What they optimize |
|---|---|---|
| **Contrarian / Red Team** | Hunts flaws, failure modes, legal risk, hidden costs | "How does this break?" |
| **First Principles** | Strips buzzwords; verifies whether fine-tuning is necessary | "Is the model actually doing the work?" |
| **Expansionist** | Identifies upside, leverage, adjacent markets | "If this succeeds wildly, what does it become?" |
| **Outsider** | Zero-knowledge clarity; tests the demo and story | "Would a judge understand this in 30 seconds?" |
| **Executor** | Schedule, data work, training, critical path | "Can this ship in 7 days?" |

### 4.2 Score table (mean of five advisors)

| Rank | Idea | Mean /80 | First-place votes | Second-place votes | Third-place votes |
|---:|---|---:|---:|---:|---:|
| **1** | **A — PayStubGuard** | **63.6** | **4** | 1 | 0 |
| **2** | **B — IEP Goal Compiler** | **58.6** | 1 | 2 | 1 |
| 3 | D — SchemeSaathi | 55.6 | 0 | 0 | 2 |
| 4 | C — MedBill Auditor | 55.4 | 0 | 0 | 0 |
| 5 | H — TariffLens | 53.4 | 0 | 1 | 2 |
| 6 | E — LeaseLens | 49.6 | 0 | 1 | 0 |
| 7 | G — TrialMatch | 46.2 | 0 | 0 | 0 |
| 8 | F — TenderIQ | 43.0 | 0 | 0 | 0 |

**Per-advisor totals:**

| Idea | Contrarian | First Principles | Expansionist | Outsider | Executor |
|---|---:|---:|---:|---:|---:|
| A | 60 | 62 | 66 | 65 | 65 |
| B | 52 | 63 | 61 | 55 | 62 |
| C | 51 | 52 | 56 | 58 | 60 |
| D | 51 | 52 | 58 | 55 | 62 |
| E | 43 | 49 | 52 | 57 | 47 |
| F | 37 | 43 | 50 | 42 | 43 |
| G | 42 | 44 | 51 | 51 | 43 |
| H | 48 | 55 | 60 | 55 | 49 |

### 4.3 Where the council agrees

1. **PayStubGuard is the highest-ceiling idea.** It has the best combination of exact labels, unique data, real-world impact, and a demo a judge can verify by hand.
2. **IEP Goal Compiler is the safest submission.** It is text-only, fast to build, and has the cleanest causal claim; it is the consensus second.
3. **Synthetic-to-synthetic evaluation is the biggest methodological risk.** Every simulator/rules-engine idea needs an out-of-generator holdout and a base+tool baseline.
4. **The 7-day/1,250-credit constraint eliminates DPO, multi-state, heavy annotation, and multi-document pipelines.** Anything that cannot ship by 16 Dec scores zero on all five criteria.
5. **The winner must show the stack.** Forge/Blueprint/Expand/Invent/AutoScientist/Visualize evidence is a judged criterion, not decoration.

### 4.4 Where the council clashes

**Clash 1 — Ceiling vs causal fit (A vs B).**
Four advisors rank PayStubGuard first because its ceiling and demo are stronger. The First Principles advisor ranks IEP first because no oracle can generate a compliant goal at inference, whereas a Python payroll calculator can compute PayStubGuard's audit. The resolution is to **reframe PayStubGuard**: the model's irreducible job is *layout-agnostic extraction, error localization, and explanation*; arithmetic is delegated to a tool. The eval must include unseen layouts and field extraction, not just arithmetic.

**Clash 2 — Synthetic labels vs rubric labels.**
PayStubGuard's labels are exact but generated; IEP's labels are rubric-based but human-defined. The Contrarian argues synthetic-to-synthetic evaluation proves generator memorization; the First Principles advisor argues IEP's rubric is a more honest ground truth. The resolution: **both need an out-of-generator holdout**; PayStubGuard additionally needs a base+calculator baseline, and IEP needs a base+engineered-prompt baseline.

**Clash 3 — Impact vs defensibility (D vs H vs C).**
SchemeSaathi has the biggest impact story but may be a rules engine in costume. TariffLens is verifiable but niche and has abundant public data. MedBill has the biggest dollar impact but is dominated by PayStubGuard and carries CPT licensing risk. The council does not recommend any of them over A/B.

### 4.5 Peer review: the blind spots

Two independent reviewers examined the anonymized advisor responses. Their findings changed the build plan:

1. **Withholding errors cannot be skipped.** The Executor's "taxes always correct, never an injected error" mitigation is wrong: withholding mistakes are among the most common real payroll errors. A model trained only on correct tax lines will confidently call a wrong-tax stub clean — the worst possible demo failure. **Fix:** inject withholding errors; validate the calculator against 20 hand-computed examples.
2. **Criteria 4 and 5 are unbudgeted.** All five advisors focused on the model and forgot the free points: visible, narrated use of Forge/Blueprint/Expand/Invent/Visualize, and the Kaggle+HF release, model card, and reproducibility. **Fix:** budget half a day for stack evidence and release.
3. **Expand is underused.** PayStubGuard in Spanish for California agricultural workers is an unclaimed, high-impact segment and a load-bearing use of Adaption's most distinctive feature. **Fix:** translate 20–30% of the data and the letter; add a Spanish/English demo toggle and 30 Spanish holdouts.
4. **Accountability and ethics.** PayStubGuard tells a low-wage worker their employer may have broken the law; retaliation risk, liability, and "not legal advice" must be explicit. IEP goals are legally enforceable commitments; FERPA means no real evaluation can appear in the demo — use synthetic profiles and require human review.
5. **Judge verification.** The release must let a judge verify the result in five minutes without the builder present: seed stubs, eval harness, logs, model card, and a one-command reproduction.

---

## 5. The winner: PayStubGuard

### 5.1 Product spec

**Name:** PayStubGuard
**Tagline:** "Upload your pay stub. Find out if you were underpaid — with the exact dollar amount and the law that backs it."

**Input:** pay stub (PDF or pasted text) + pay period + state (default California).
**Output:** structured JSON audit with extracted fields, findings, expected/actual/delta, rule citation, confidence, total underpayment, and an "ask HR" letter. Clean stubs return `clean: true`.

**Scope:** California hourly workers, federal FLSA + California Labor Code + IWC Wage Orders. Spanish localization for agricultural workers. No other states until after submission.

### 5.2 Why it wins on each criterion

| Criterion | Evidence |
|---|---|
| **Measurable improvement** | Finding F1, error-type accuracy, dollar MAE, exact total match, JSON validity, false positives on clean stubs; base vs tuned; in-generator vs out-of-generator. |
| **Dataset originality** | A payroll simulator that generates pay stubs with known errors and exact dollar labels; no public dataset like this exists. Jurisdiction-parameterized: each new state is a config file. |
| **Real-world impact** | Industry surveys estimate 40% of workers report a payroll error; 82M affected; ~$7B/year in penalties; low-wage workers are the least able to detect errors. |
| **Technical implementation** | Forge/Invent/Blueprint/Expand + AutoScientist SFT (2 iterations, 4B LoRA) + Visualize; the simulator is a reusable ground-truth engine. |
| **Open release** | HF model card + LoRA, Kaggle model/dataset mirror, GitHub simulator/eval/demo, one-command reproduction. |

### 5.3 Dataset and simulator

**Simulator components:**

- Employee profiles: hourly rate ($15–$60), filing status, allowances, pre-tax deductions, post-tax deductions, bonus/shift differential.
- Time entries: daily hours for 7 days, meal/rest records, overtime, seventh-day work.
- Payroll calculator: federal FLSA + California daily/weekly overtime, double time, meal/rest premiums, regular rate, withholding (documented approximation), SDI, net pay.
- Error injector: 0–3 errors per stub, with exact expected/actual/delta labels.
- Renderer: 3 pay-stub templates (ADP-like, Gusto-like, generic) as text + PDF; randomize fonts, spacing, and field order.

The core rows are generated locally so the labels stay exact. **Invent a Dataset** [S6] is used only for edge-case augmentation, not for the ground truth.

**Splits:**

| Split | Rows | Purpose |
|---|---:|---|
| Train | 2,000 | SFT |
| Dev | 250 | Error analysis |
| Test (in-generator) | 250 | Held-out |
| Test (out-of-generator) | 30 | Independent generator or real/redacted stubs |
| Clean control | 200 | False positives |

**Data quality:** every label deterministic; validate against 20 hand-computed examples; no LLM-as-judge labels; Visualize checks error-type coverage and template leakage.

### 5.4 Model and training

| Setting | Choice |
|---|---|
| Base model | `Qwen/Qwen3.5-4B` (reasoning-capable, 1,000-row min, LoRA) or `google/gemma-3-4b-it` |
| Method | SFT (`training_method="instruction"`) |
| Rows | 2,000 |
| Iterations | 2 (`max_iterations=2`) |
| Target win rate | 0.70 |
| LoRA | default; rank ≤ 64 |
| DPO | No — 12,000 pairs would consume the budget |

The app walkthrough [S8] documents the same steps: choose a model-size range, map the prompt/completion columns, configure augmentation, review the recipe, and confirm the order summary before launching.

### 5.5 Evaluation design

**Metrics:** finding micro/macro-F1; error-type accuracy; dollar MAE; exact total match; JSON validity; false positives per clean stub (< 0.2); citation accuracy; out-of-generator gap.

**Baselines:** base model; base + chain-of-thought; **base + Python calculator** (the strongest); deterministic rules engine (upper bound).

**Smoke test before credits:** base model on 50 stubs (25 error, 25 clean). If base F1 > 0.50, harden the task (multi-error, noisy layouts, ambiguous meal records) or pivot. If tuned F1 < 0.30 after iteration 2, a 4B model cannot do multi-rule reconciliation; narrow to the top 3 error types or pivot.

**The non-negotiable:** evaluate on 30 out-of-generator stubs and report the gap. If the gap is > 20 points, the model is memorizing the renderer.

### 5.6 Live demo

**Stack:** Gradio on Hugging Face Spaces.

**Flow:**
1. Pick a sample: "Clean stub", "Overtime error", "Meal premium error", or upload your own.
2. Extracted fields appear in an editable table.
3. The audit shows total underpayment (big number), findings table, highlighted source lines, and the "ask HR" letter.
4. "Show the math" toggle displays the arithmetic.
5. English/Spanish toggle.

**Reliability:** pre-load 3 sample stubs; cache their outputs; fall back to pasted text if PDF parsing fails. The demo must never depend on the judge's file.

### 5.7 Seven-day plan

| Day | Work | Deliverable |
|---|---|---|
| **D1 (Dec 10)** | Build payroll simulator + error taxonomy; 500 stubs; hand-validate 20; base-model smoke test. | Simulator v1, 500 rows, base F1 |
| **D2 (Dec 11)** | 2,500 rows + 3 templates; out-of-generator set (30); Spanish sample (Expand); upload to Adaption; Visualize. | Dataset + coverage report |
| **D3 (Dec 12)** | First AutoScientist run (2,000 rows, 2 iterations, 4B LoRA); eval harness. | Run 1 + eval |
| **D4 (Dec 13)** | Error analysis; add data for weak error types; second run if needed; out-of-generator eval. | Run 2 + eval table |
| **D5 (Dec 14)** | Gradio demo + samples + letter + Spanish toggle; model card. | Live demo |
| **D6 (Dec 15)** | Publish HF + Kaggle; logged-out test; 90-sec video; idea description; stack evidence. | Public release |
| **D7 (Dec 16)** | Buffer; final QA; submit early. | Submission |

### 5.8 Credit budget

| Item | Estimate |
|---|---:|
| Dataset creation/adaptation | 50–100 |
| AutoScientist run 1 (2 iterations) | 250–400 |
| AutoScientist run 2 (if needed) | 150–250 |
| Buffer | 300+ |
| **Total** | **≤ 1,250** |

Use `estimate=True` before every run. Never spend to zero.

### 5.9 Risks and mitigations

| Risk | Mitigation |
|---|---|
| **Legal-advice framing** | "Audit assistant, not legal advice." Cite official rules; recommend a lawyer for disputes. |
| **Synthetic-to-synthetic overfitting** | 30 out-of-generator stubs; report the gap; include real/redacted samples. |
| **PDF/OCR failure on stage** | Pre-loaded samples; pasted-text fallback; text-based PDFs; cached outputs. |
| **Base+calculator baseline too strong** | Smoke test; if F1 ≥ 0.75, pivot to IEP. |
| **Model too weak** | Narrow to top 3 error types; chain-of-thought; Qwen3.5-9B if credits allow. |
| **Withholding errors skipped** | Inject them; validate the calculator against 20 hand-computed examples. |
| **Spanish scope creep** | Translate only a stratified 20–30% sample + the letter; 30 Spanish holdouts. |
| **Credits run out** | Estimate every run; 4B model; 2 iterations; no DPO. |
| **Accountability/retaliation** | Add a safety note: "This is an audit, not legal advice. You may wish to consult a lawyer or state labor agency. Do not share your stub publicly." |
| **Time** | Freeze scope to California; no multi-state; no vision model; no fine-tuning the demo. |

### 5.10 Submission checklist

- [ ] HF model repo public: LoRA weights, model card, inference example.
- [ ] Kaggle model/dataset public: mirrored weights + dataset + model card.
- [ ] GitHub public: simulator, training/eval scripts, demo, README with reproduction.
- [ ] Idea description: problem, user, baseline, approach, headline result, links.
- [ ] Eval table: base vs tuned, in-generator vs out-of-generator, false positives, dollar MAE.
- [ ] Model card: intended use, limitations, training data, eval, license, ethical considerations.
- [ ] Demo live: 3 sample stubs, English/Spanish, logged-out test.
- [ ] 90-second video.
- [ ] Stack evidence: Forge/Blueprint/Invent/Expand/AutoScientist/Visualize screenshots and logs.
- [ ] All links tested logged out.
- [ ] Submitted by Dec 16.

---

## 6. The pivot: IEP Goal Compiler

### 6.1 When to pivot

Pivot to IEP if any of the following is true by the end of Day 2:

- The base model + Python calculator reaches F1 ≥ 0.75 on 50 out-of-generator stubs.
- The simulator's labels cannot be hand-verified at >95% accuracy.
- The first AutoScientist run fails or the credit spend exceeds 600 before iteration 2.
- The PDF path is too fragile for a reliable live demo.

### 6.2 Product spec

**User:** special-education teachers/case managers.
**Input:** psychoeducational evaluation + present levels + student profile.
**Output:** five SMART goals with baseline, target, condition, measurement, timeframe, progress-monitoring plan; aligned to standards.

### 6.3 Dataset and eval

- Public IEP goal banks (2,000+ goals) + state guidance; annotate required components.
- 1,500 synthetic student profiles from public evaluation exemplars.
- 150 held-out profiles, **split by district template**.
- Metrics: component completeness (rules-based), measurability rubric (1–5), base vs tuned; base + maximally engineered prompt as the strongest baseline.

### 6.4 Demo

Paste an evaluation → editable goal table → progress-monitoring plan. Include a "before/after" showing a vague goal turned into a compliant one. Add a human-review disclaimer: goals are legally enforceable; a qualified team must review.

### 6.5 Seven-day plan

| Day | Work |
|---|---|
| D1 | Freeze the 12-line component rubric; curate 2,000 goals; normalize to 10 domains. |
| D2 | Label components; 150 human spot-checks; 1,500 synthetic profiles. |
| D3 | 160 held-out profiles split by district template; upload to Adaption; Visualize. |
| D4 | SFT run 1 (1,200 rows, 2 iterations); rules-based completeness parser. |
| D5 | Eval; error analysis; run 2 if delta < 10 points. |
| D6 | Demo + export; self-scored rubric on 40 outputs (disclosed). |
| D7 | HF/Kaggle release; model card; submit. |

### 6.6 Risks

- **Ceiling effect:** base models already write plausible goals. The engineered-prompt baseline is the kill test.
- **Subjectivity:** use a rules-based component checker, not an LLM judge.
- **FERPA/privacy:** synthetic profiles only; no real student data in the demo.
- **Legal enforceability:** goals are commitments; require human review; "not legal advice."

---

## 7. Third place and what not to build

### 7.1 SchemeSaathi (third on mean, with a caveat)

SchemeSaathi has the biggest impact story and a genuine use of Expand (Hindi). But it is a rules engine in costume: eligibility is a total function of the structured profile, and the rules engine can be re-run at inference. The council recommends it only if scoped to **45 central schemes** with a hand-verified rule YAML, and only if PayStubGuard pivots. A 2,066-scheme extraction in 3 days is fantasy.

### 7.2 TariffLens (the verifiability play)

TariffLens has the cleanest right/wrong demo and a real B2B pain ($1.2B/year in misclassification costs). But the 1M-row public corpus hurts dataset originality, the label space is huge, and the audience is niche. Scope to one HS chapter (e.g., 61/62 textiles) if you want a fallback with a crisp top-1/top-3 metric.

### 7.3 Why not the others

| Idea | Why not |
|---|---|
| **MedBill Auditor** | CPT/AMA licensing; medical-coding complexity; architecturally dominated by PayStubGuard. |
| **LeaseLens** | Legal-advice risk; ClauseClear already exists; annotation-heavy; less verifiable than a dollar audit. |
| **TenderIQ** | 30k-token documents; 1,500 annotated requirements; enterprise tools; 7 days is not enough. |
| **TrialMatch** | Medical harm from a false "eligible"; criteria parsing is a research task; prior art (TrialGPT). |

---

## 8. Immediate action plan (today and tomorrow)

### Today (9 Dec)

1. **Confirm your HackCulture registration** for the Adaptive Intelligence Challenge. If you have not registered, do it now: the submission window opens 10 Dec.
2. **Confirm your Adaption signup** through the link shared after registration. The event says this is mandatory to receive credits and participate [S1].
3. **Check your Adaption balance** (should be 1,000 + 250 credits). If the credits are missing, contact `support@hackculture.in` before building.
4. **Create the repo** `paystubguard` with `simulator/`, `data/`, `train/`, `eval/`, `demo/`, `release/`.
5. **Write the audit JSON schema** and the 12-error taxonomy. Freeze them.
6. **Build the simulator v0** for 3 error types (overtime, meal premium, unauthorized deduction) and 100 stubs.
7. **Run the base model** on 20 stubs. Record F1, JSON validity, and failure modes.

### Tomorrow (10 Dec)

1. Expand the simulator to all 12 error types and 500 stubs.
2. Hand-validate 20 stubs against the FLSA/California rules.
3. Build the out-of-generator set (10 stubs from a different template).
4. Run the base + Python calculator baseline.
5. If the baseline is not too strong, scale to 2,000 rows and upload to Adaption.
6. Start the first AutoScientist run by the evening.

### The one thing that matters most

**Do not spend the first three days perfecting the simulator.** The winning submission is a credible model + a live demo + a release, not a perfect payroll engine. Freeze the scope at California and 12 error types, get the first training run started by Day 3, and leave Day 7 for the release and submission.

---

## 9. Sources

| ID | Source | URL | Accessed |
|---|---|---|---|
| S1 | HackCulture event page, "Adaptive Intelligence Challenge" | https://hackculture.io/hackathons/adaptive-intelligence-challenge | 9 Dec 2026 |
| S2 | HackCulture public event JSON | https://api.hackculture.io/api/v1/hackathon?slug=adaptive-intelligence-challenge | 9 Dec 2026 |
| S3 | HackCulture blog, "Build Your Own AI Model" | https://hackculture.io/blog/build-your-own-ai-model-adaptive-intelligence-challenge | 9 Dec 2026 |
| S4 | Adaption docs, AutoScientist overview | https://docs.adaptionlabs.ai/autoscientist/overview | 9 Dec 2026 |
| S5 | Adaption docs, supported models | https://docs.adaptionlabs.ai/autoscientist/supported-models | 9 Dec 2026 |
| S6 | Adaption docs, Invent a Dataset | https://docs.adaptionlabs.ai/adaptive-data/invent-a-dataset | 9 Dec 2026 |
| S7 | Adaption docs, running AutoScientist | https://docs.adaptionlabs.ai/autoscientist/running-autoscientist | 9 Dec 2026 |
| S8 | Adaption docs, AutoScientist app walkthrough | https://docs.adaptionlabs.ai/runbooks/autoscientist-app-walkthrough | 9 Dec 2026 |
| S9 | Adaption docs, FAQ | https://docs.adaptionlabs.ai/resources/faq | 9 Dec 2026 |
| S10 | Carson Rodrigues, "PolyChart: a model that scores how much a chart lies" | https://www.kaggle.com/writeups/carsonrodrigues/polychart-how-much-a-chart-lies | 9 Dec 2026 |
| S11 | Jainam Shah, HelaLM (LinkedIn) | https://www.linkedin.com/posts/jainamshahh_super-happy-to-finally-share-this-helalm-activity-7483602530753486848-Rw0W | 9 Dec 2026 |
| S12 | Jainam Shah, CashSage (LinkedIn) | https://www.linkedin.com/posts/jainamshahh_i-just-won-2nd-place-in-the-personal-finance-activity-7503145360157151232-8hmc | 9 Dec 2026 |
| S13 | Danial Sultanov, scam-risk model (LinkedIn) | https://www.linkedin.com/posts/danial-sultanov_i-just-won-7000-across-two-of-adaption-activity-7497703019891929088-tH7q | 9 Dec 2026 |
| S14 | Naos evidence-based nutrition model card | https://huggingface.co/parissharpe/naos-evidence-based-nutrition | 9 Dec 2026 |
| S15 | Remote 2024 payroll survey; payroll error statistics | https://workintelhub.com/blogs/payroll-error-statistics | 9 Dec 2026 |
| S16 | American Payroll Association / IRS payroll penalty estimates | https://netchex.com/blog/why-payroll-errors-are-a-leading-driver-of-hourly-employee-turnover | 9 Dec 2026 |
| S17 | U.S. Department of Education, IDEA student counts (via IEP market report) | https://mytelo.ai/iep/iep-goal-bank | 9 Dec 2026 |
| S18 | IEP paperwork and workload studies | https://remainingproblems.com/problems/309fb85a-b474-4cd4-b2c3-4cfeeef2db84 | 9 Dec 2026 |
| S19 | Medical billing error statistics | https://www.billerror.com/blog/check-medical-bill-for-errors | 9 Dec 2026 |
| S20 | myScheme / 2,066-scheme dataset | https://github.com/Aryan-Pardeshi/gov-myscheme-dataset | 9 Dec 2026 |
| S21 | Model Tenancy Act 2021 and Indian tenant-rights reporting | https://www.scconline.com/blog/post/2026/07/29/tenant-rights-in-india-legal-protections-every-renter-should-know | 9 Dec 2026 |
| S22 | Loopio 2026 RFP benchmarks (via industry summaries) | https://www.bidara.ai/research/rfp-statistics | 9 Dec 2026 |
| S23 | Clinical trial recruitment statistics | https://www.2020onsite.com/eyes-on-research/3-common-barriers-to-patient-recruitment-in-clinical-trials | 9 Dec 2026 |
| S24 | HS misclassification cost estimates | https://www.shipfinex.com/blog/hs-codes-for-shipping | 9 Dec 2026 |
| S25 | GitHub prior-art searches (pay stub, IEP, schemes, leases, RFP, trials, HS) | https://github.com/search | 9 Dec 2026 |
| S26 | Agent Reach: GitHub/Reddit/YouTube/web research | https://github.com/Panniantong/Agent-Reach | 9 Dec 2026 |
| S27 | Tavily market/pain-point searches | https://tavily.com | 9 Dec 2026 |
| S28 | last30days engine run (limited HN coverage) | local skill output | 9 Dec 2026 |
| S29 | Council skill and anonymized advisor responses | `/Users/jaygopal/research/aic-2026/council-anonymized-responses.md` | 9 Dec 2026 |
| S30 | Peer reviews 1 and 2 | `/Users/jaygopal/research/aic-2026/council-transcript-2026-12-09.md` | 9 Dec 2026 |

---

## Appendix A — Exact judging criteria

From the event rules [S1]:

> "Submissions will be evaluated on:
> - **Measurable performance improvement** over baseline
> - **Quality and originality** of the adapted training dataset
> - **Real-world applicability** and impact
> - **Technical implementation** and use of Adaptive Data, AutoScientist and Visualize
> - **Open release quality** (model card, documentation, reproducibility) and submission on Kaggle and Hugging Face"

No weights, scoring scale, or benchmark are published [S1][S2].

## Appendix B — Submission fields

| Field | Required |
|---|---|
| Briefly describe your idea | Yes |
| Project GitHub repository | No |
| Social media post links (Instagram/LinkedIn/X) | No |
| Kaggle Link | Yes |
| Hugging Face Link | Yes |
| Additional URL | No |

One submission only; no edits after submission [S1][S2].

## Appendix C — Adaption model and credit constraints

| Constraint | Value |
|---|---|
| SFT minimum | ~1,000 rows |
| DPO minimum | 12,000 preference pairs |
| Practical model | Qwen3.5-4B/9B, Gemma 3 4B, Llama 3.2 3B |
| AutoScientist iterations | 1–5 |
| Invent a Dataset limit (Free) | 5,000 rows/request |
| Credits | 1,000 + 250 |
| DPO | Avoid for this budget |

## Appendix D — Build plan

The full 7-day PayStubGuard build plan is at:
`/Users/jaygopal/research/aic-2026/paystubguard-build-plan.md`

## Appendix E — Council transcript

The full council transcript, including the dossier, all five advisor responses, both peer reviews, and the chairman synthesis, is at:
`/Users/jaygopal/research/aic-2026/council-transcript-2026-12-09.md`

---

*Prepared from primary sources on 9 December 2026. The contest rules and platform limits can change; verify critical facts with `support@hackculture.in` before spending credits.*
