# Council Transcript — Adaptive Intelligence Challenge 2026

**Date:** 9 December 2026
**Question:** Which of eight candidate project ideas is most likely to win the Adaptive Intelligence Challenge 2026, given ~7 days, 1,250 credits, a solo builder, a 4B–9B model, and the requirement that judges can experience a live, correct demo?

**Roster:**
- The Contrarian / Red Team
- The First Principles Thinker
- The Expansionist / Strategist
- The Outsider / Domain Skeptic
- The Executor / Pragmatic Engineer

**Dossier:** `/Users/jaygopal/research/aic-2026/ideas-dossier.md`
**Final report:** `/Users/jaygopal/research/aic-2026/adaptive-intelligence-challenge-2026-winning-project.md`
**Build plan:** `/Users/jaygopal/research/aic-2026/paystubguard-build-plan.md`

---

## 1. Research dossier (summary)

The dossier defines the contest constraints (individual, online, 1,250 credits, SFT min 1,000 rows, DPO min 12,000, 4B–9B practical model, open weights on Kaggle + HF, 7 days), the five published judging criteria, the prior winners' pattern (PolyChart, CashSage-4B, HelaLM, scam-risk 4B, Naos), and eight candidate ideas:

| ID | Idea | Core label |
|---|---|---|
| A | PayStubGuard — pay-stub underpayment auditor | Exact simulator labels |
| B | IEP Goal Compiler — compliant IEP goal generator | Rules-based rubric |
| C | MedBill Auditor — medical-bill error detector | Exact simulator labels |
| D | SchemeSaathi — government-scheme eligibility | Rules-engine labels |
| E | LeaseLens — rental-agreement risk auditor | Annotated clause labels |
| F | TenderIQ — RFP compliance matrix | Annotated requirement labels |
| G | TrialMatch — clinical-trial eligibility matcher | Criteria-based labels |
| H | TariffLens — HS-code classifier with citations | Official HS codes |

The full dossier is the source for all eight specs; it is not reproduced here to avoid duplication.

---

## 2. Advisor responses

### 2.1 The Contrarian / Red Team

**Ranking:** 1) PayStubGuard, 2) IEP Goal Compiler, 3) SchemeSaathi.

**Response:**

The eight ideas share one structural weakness nobody in the dossier names: **every eval is synthetic-to-synthetic**. You generate labels with your own simulator/rules engine, tune on them, then test on held-out rows from the same generator. That proves memorization of your generator, not task competence. CashSage's 1.3% → 100% is a contamination signal, not a triumph. Any idea that can't produce even 20–30 *out-of-generator* holdout items is one judge question away from collapsing ("would this work on a real ADP stub?"). This single fact reorders the whole list.

Second: the deadline is 7 days (10–17 Dec), not 8, and 1,250 credits buys roughly one SFT run with 2 iterations at 2–3k rows. **Any idea needing two training rounds or a data-construction sink longer than 3 days is a non-starter**, because a half-built submission scores zero on all five criteria.

**1. A — PayStubGuard.** The only idea where the label is arithmetic-exact, the governing law is public domain (FLSA, CA Labor Code, DIR orders — no CPT/AMA licensing landmine, unlike C), and the dataset genuinely does not exist publicly. It also has a real reasoning core, not just OCR: whether a meal premium was owed depends on shift length *and* whether a meal was recorded, which is contextual, not a calculator call. The simulator is a 2-day build with fully verifiable labels; credits go to training, not to data archaeology.

**2. B — IEP Goal Compiler.** Pure text in, table out. No OCR, no live-demo fragility, no dollar math, no licensing, 4B model is sufficient. It ships. That is its entire case — and in a field where 3 of 8 ideas won't reach submission, shipping is worth a lot. Its weakness is brutal: IEP goal banks are the *canonical* public dataset, so dataset originality is near zero, and a competent base model already hits high component-completeness — the ceiling effect will eat criterion 1 alive.

**3. D — SchemeSaathi.** Best impact story and the only idea that legitimately uses Expand (Hindi), which is a real stack-fit differentiator. But extracting enforceable rules from 2,066 schemes plus state variations, solo, in 3 days, with invisible extraction errors, is fantasy. Ranked third only because C is disqualified and H is a trap.

**Scores (BaseΔ/Data/Impact/Stack/Demo/7-day/Credits/Defens):**
A 8/9/8/7/7/7/7/7 = 60; B 4/4/8/8/8/9/8/3 = 52; C 7/8/8/7/6/4/6/5 = 51; D 6/6/9/9/6/3/6/6 = 51; H 6/3/5/6/7/8/8/5 = 48; E 6/5/6/6/6/5/6/3 = 43; G 6/5/9/6/5/3/4/4 = 42; F 5/6/5/5/5/3/4/4 = 37.

**Biggest risk + kill criterion:**
- **A:** *Risk* — the demo is a PDF, and PDFs break on stage. **Kill:** if the base model already scores error-detection F1 > 0.5 on your 50-row smoke set, the task is too easy — no delta to show. If after iteration 2 tuned F1 is still < 0.30, a 4B model can't do multi-rule reconciliation; abandon.
- **B:** *Risk* — ceiling effect. **Kill:** if the base model hits > 85% component completeness on 30 held-out profiles at iteration 1, there is no measurable improvement to claim. Pivot to error *repair* (vague goal → compliant goal), which has a far lower baseline.
- **D:** *Risk* — invisible rule-extraction errors poison labels. **Kill:** if you cannot hand-verify 150 random extracted rules against source PDFs at > 90% accuracy by end of day 3, the labels are noise; stop.

**Why #1 loses to #2:** Judges score "did the model get better" faster than "was the problem hard." A shows a messy multi-metric story (F1, type-match, dollar MAE) through a fragile PDF path; B shows one crisp rules-based number a judge can verify in 30 seconds through a demo that cannot break. If A's OCR slips once live, or a judge asks "isn't this just a calculator?", B wins by default — and B's 8.2M-students-and-teacher-shortage narrative lands harder on a panel than payroll arithmetic.

---

### 2.2 The First Principles Thinker

**Ranking:** 1) IEP Goal Compiler, 2) PayStubGuard, 3) TariffLens.

**Response:**

SFT on 1k–3k rows reliably teaches **format, policy, and local judgment**. It does not teach lookup tables or multi-step arithmetic. So I rank on three premises: (1) labels are script-verifiable, (2) the process that produced the labels cannot be run at inference, (3) the skill is in-distribution for a 4B. Any idea failing (2) is a tool-call app with a model bolted on, no matter how good the eval looks. Also discount: "80% of bills have errors" and "$210B overcharges" are billing-advocacy estimates, not peer-reviewed.

**1. B — IEP Goal Compiler (63).** The only idea passing all three premises. No oracle emits a compliant, individualized goal — ground truth is a *rubric* (baseline, target, condition, measurement, timeframe) applied to generative text, which is precisely what SFT does well. The base 4B fails structurally: it writes vague goals and silently omits baselines. 1.5k profile→goal pairs sits comfortably in-distribution for a bounded document schema. Text-only means no OCR, no PDF rendering, no arithmetic — all seven days go to data quality and eval. It is also the cheapest to falsify, which is a virtue, not a weakness.

**2. A — PayStubGuard (62).** Highest ceiling and the most visceral demo: a dollar figure found on a stub the judge recognizes. Data is genuinely new and exactly labeled. But it fails premise (2) as stated — given hours and rates, a Python payroll engine computes the audit at inference. The defensible reframe: the model does *layout-agnostic extraction and error localization*, arithmetic delegated to a tool. Real, but a sharp judge asks why the model is there. Conditionally #1.

**3. H — TariffLens (55).** The most intellectually honest task — HS classification is irreducibly semantic (GRI, essential character), no oracle exists, labels are exact official codes. It fails premise (3): 2k rows cannot cover 5,000+ six-digit codes, base models are already decent, and HSClassify/HSCodeComp create contamination risk. Viable only scoped to one chapter (~150 codes).

**Scores:** B 8/7/9/7/8/9/9/6 = 63; A 9/8/9/7/9/6/7/7 = 62; H 7/6/7/6/8/6/8/7 = 55; D 8/5/10/8/7/5/6/3 = 52; C 8/7/8/6/8/5/5/5 = 52; E 6/6/7/6/7/6/7/4 = 49; G 6/6/9/5/6/4/5/3 = 44; F 6/6/7/5/6/4/5/4 = 43.

**Causal claims and one-day falsifiers:**
- **B:** *Conditioning on 1.5k profile→annotated-goal pairs causally raises component completeness and measurability on unseen profiles, beyond the best prompt.* Falsify: 60 held-out profiles, base model with zero-shot vs. a maximally engineered prompt naming all five components plus 3 exemplars; score with the same script. If engineered prompt ≥85% completeness and ≥4.0/5 measurability, abandon — no headroom. Cost: ~20 credits, one afternoon.
- **A:** *The tuned model localizes/classifies errors on stubs from a generator it never saw, not just reproducing training templates.* Falsify: build two independent generators (different layouts, rounding, state-rule subsets) in half a day; eval on 50 stubs from generator B with base+prompt+Python calculator. If base+tool F1 ≥0.75, or the tuned-vs-base delta vanishes when the calculator is available, the fine-tune is decorative.
- **H:** *A 4B tuned on ~2k examples beats base on held-out codes within a scoped chapter, surviving contamination screening.* Falsify: pick HS 84 or 85; 200 descriptions absent from HSClassify/HSCodeComp; measure base top-1/top-3. If base top-3 ≥80% in-chapter, ceiling too low; if top-1 <20% after a 200-row smoke fine-tune, capacity mismatch is fatal.

**Most likely exposed as a costume:** SchemeSaathi — eligibility is a total function of the structured profile; the rules engine can be re-run at inference; strip the model and the product still works. Runner-up: MedBill, where the simulator is a toy fee schedule and the eval grades the model against the builder's own simplification.

---

### 2.3 The Expansionist / Strategist

**Ranking:** 1) PayStubGuard, 2) TariffLens, 3) IEP Goal Compiler.

**Response:**

**1. A — PayStubGuard (66/80).** This is the only idea where the artifact you build in seven days is a *business asset*, not a demo. A payroll simulator that emits exact dollar labels is not a dataset; it's a jurisdiction-parameterized rules engine that generates infinite ground truth. CashSage already proved Adaption's judges reward this pattern (1.3% → 100%, p=1.2e-178), but PayStubGuard points it at a bigger, angrier user: 82M US workers who cannot check their own pay. If it succeeds wildly, it becomes the verification layer for every payroll run in America — an audit API sitting between workers and ADP/Gusto/Rippling, and a wage-theft screening tool states buy. Judges get a two-minute demo with a *dollar figure they can verify by hand*. That is the strongest demo in the set. Risk: synthetic pay stubs may be cleaner than real OCR input.

**2. H — TariffLens (60/80).** The best wedge in the set, and the one everybody will underrate because "niche B2B." HS classification is not the product — it's the front door to landed cost, FTA qualification, Section 301/232 exposure, and duty drawback. Every output converts to money, and the hierarchy (chapter → heading → subheading) turns a 10,000-class problem into three verifiable 4B-sized steps. The compounding asset is the CROSS binding-rulings corpus plus a date-versioned tariff schedule: labeled precedent nobody wants to maintain, and it expires annually, which is exactly what makes it defensible. Risk: top-1 accuracy on 10-digit codes may plateau where the base model already is.

**3. B — IEP Goal Compiler (61/80).** The risk-adjusted pick and the best "Adaption values" story: 8.2M IDEA students, 45-state teacher shortage, a domain where an open-weights model is genuinely the right answer because student data cannot leave the district. Lowest feasibility risk of the eight, so it's the most likely to actually ship polished. Risk: Goalbook exists, and base models are improving at "write a SMART goal" fast — defensibility is the ceiling, not the floor.

**Scores:** A 9/8/8/8/9/8/8/8 = 66; B 8/7/8/8/8/9/9/4 = 61; H 8/8/7/7/8/7/8/7 = 60; D 7/7/9/9/8/6/7/5 = 58; C 8/7/9/7/8/5/6/6 = 56; E 7/6/6/7/8/6/8/4 = 52; G 7/6/9/7/7/4/6/5 = 51; F 7/6/7/7/7/4/6/6 = 50.

**Expansion paths:**
- **A:** → payroll-verification API for HR/fintech platforms + state labor-agency wage-theft screening. Compounding: the simulator — each new state is a config file, and generated ground truth means your eval harness never runs out.
- **H:** → landed-cost copilot for cross-border sellers and brokers. Compounding: the rulings + dated tariff corpus, which must be maintained forever and therefore repels competitors.
- **B:** → district compliance layer (goal quality, progress monitoring, audit trail), then the measurability rubric generalizes to 504 plans, BIPs, and therapy plans. Compounding: the annotated component taxonomy, which becomes a scoring model for *any* plan document.

**Most underrated:** H. Everyone scored it "niche audience, existing classifiers" and stopped. But classification is the cheapest possible wedge into trade compliance — a market where a wrong code is a $40k penalty, not an inconvenience. D is the runner-up: it's the only idea that uses Expand as a load-bearing feature, and "last-mile benefits in 242 languages" is the story Adaption most wants to tell about itself.

---

### 2.4 The Outsider / Domain Skeptic

**Ranking:** 1) PayStubGuard, 2) LeaseLens, 3) TariffLens.

**Response:**

**Two curse-of-knowledge problems.** The dossier is written for an American judge — FICA, IEPs, EOBs, clinical trials. The deadline is IST and the host is India-based, so the room is probably Indian; that quietly re-prices A, C, and D. Worse, six of eight ideas are the same product: document in, audit table out, letter attached. By the second pitch, judges will feel the template.

**1. A — PayStubGuard.** Clearest problem in the set: your paycheck is short, here is the dollar amount. A judge needs zero domain education to see $1,023 owed vs $902 paid. The simulator yields exact dollar labels — the only labels a 4B can learn and a judge can check. It is CashSage's skeleton in a new suit, but the suit is new and the demo is the best here. Scope to California; "50 states" loses the week.

**2. E — LeaseLens.** The most locally legible idea: an Indian judge has signed a lease or watched a deposit evaporate. Output is a quote, not a paraphrase, and quotes earn trust. The trap is tone — it must flag and draft, never rule. ClauseClear means the bar is "better on Indian law," not "first."

**3. H — TariffLens.** Coldest audience, cleanest verification. Base model confidently wrong, tuned model right, three alternatives with duty deltas — a ten-second reveal, and the only idea where a judge sees the model be *correct*, not merely plausible. Originality is the weak leg: the 1M-row corpus exists, so your contribution is the held-out set and the abstention behaviour. Say that out loud.

**Scores:** A 9/8/8/8/9/7/8/8 = 65; C 8/8/9/8/9/4/7/5 = 58; E 7/7/8/7/8/6/8/6 = 57; H 8/6/7/7/7/7/7/6 = 55; D 7/6/9/9/6/6/8/4 = 55; B 7/6/7/8/4/9/8/6 = 55; G 8/7/9/7/5/4/6/5 = 51; F 6/5/7/6/4/5/6/3 = 42.

**30-second demos:**
- **A:** "One stub: 86 hours at $22, a missed meal premium, a $45 uniform deduction. Model: overtime short $121, meal premium $88, deduction unauthorized under Labor Code §2802 — $254 recoverable. Base model, same stub: 'appears correct.'" *First question:* "You generated the errors — of course you find them. What's your false-positive rate on a clean stub?"
- **E:** "Six-page Bangalore lease. Clause 4(c): deposit retained for 'normal wear and tear' — high risk, contrary to Model Tenancy Act §11. Clause 9: entry without notice — high. Clause 12: two months' notice for tenant, one for landlord — asymmetric. Here's the email." *First question:* "That's a legal opinion from a 4B model. Who's liable when it's wrong, and why isn't this ClauseClear?"
- **H:** "Type 'women's cotton knitted T-shirt, screen-printed.' Base says 6110.20 — sweaters. Tuned says 6109.10, duty 16.5%, GRI 1 citation, alternatives with duty deltas." *First question:* "One in eight wrong is still wrong. Why would a broker trust this over a tariff lookup?"

**Story vs demo:** Best story, worst demo: G TrialMatch — dying patients, 80% of trials under-enrolled, and a demo that is a ranked list no judge can verify. Worst story, best demo: H — customs codes are the least sexy problem in the dossier and produce the crispest right/wrong moment. That mismatch is exactly why H is in my top three and G is not.

---

### 2.5 The Executor / Pragmatic Engineer

**Ranking:** 1) PayStubGuard, 2) IEP Goal Compiler, 3) SchemeSaathi (scoped to 45 central schemes).

**Response:**

**Budget reality:** ~78 builder-hours before deadline (10–12 h/day × 7) plus 5 h on 17 Dec. Credit split I would hold: 250–350 data generation, 550–650 training (two SFT runs at 2+1 iterations), 100 eval, 150 reserve. Anything needing DPO or a third full run is out of scope.

**1. A — PayStubGuard.** Best ceiling per unit of work. One bounded artifact, the payroll simulator, emits every label and every dollar delta; that is the CashSage pattern and it produces the largest, most defensible base-vs-tuned gap in the set. Execution risk is concentrated in a single testable Python file (~10–12 h) rather than spread across annotation. The demo is the strongest here: paste a stub, see a red dollar figure. Cut scope to 6 error types and hold taxes correct-but-never-wrong to keep the simulator honest.

**2. B — IEP Goal Compiler.** The cheapest path to a *finished, judged* submission. Text-only, no simulator, no OCR, deterministic rules-based eval you can write in 90 minutes, and a two-minute demo. It will not blow up; it may simply score lower on measurable improvement because base models already write plausible goals and the gains are completeness/measurability, which judges may read as stylistic.

**3. D — SchemeSaathi, hard-scoped to 45 central schemes.** Exact multi-label eligibility labels from a hand-encoded rules engine, plus citation accuracy as an objective metric and a free Hindi checkbox via Expand. The upside is real impact; the cost is that rule encoding is a single point of failure and one ambiguous clause can eat four hours.

**Scores:** A 9/9/8/9/9/7/6/8 = 65; B 6/7/8/9/8/9/9/6 = 62; C 9/9/9/8/9/3/5/8 = 60; D 8/8/9/9/8/6/8/6 = 62; E 6/5/7/7/7/4/7/4 = 47; F 6/6/7/6/6/3/4/5 = 43; G 6/6/9/5/6/2/4/5 = 43; H 6/3/6/5/7/9/9/4 = 49.

**Day-by-day (A):**
- D1 (6 h): JSON audit schema, 6 error types, 20 hand-computed gold stubs as unit tests.
- D2 (12 h): CA OT (daily >8, weekly >40, 7th-day), meal/rest premium, FICA/SDI, deductions; 400 stubs; verify 30 by hand.
- D3 (12 h): scale to 2,400 stubs + 230 held-out; mitigate label invariants by recomputing from simulator state.
- D4 (10 h): SFT run 1, 1,200 rows, LoRA, 2 iterations (~450 credits); eval harness + demo shell in parallel.
- D5 (10 h): base vs tuned on 200 stubs; add clean-stub negatives so it stops hallucinating errors; run 2, 1 iteration (~250 credits).
- D6 (10 h): demo polish, 20 canned stubs, latency <15 s, Visualize charts.
- D7 (12 h): model card, dataset card, GGUF, HF + Kaggle, repro script, 90 s video.
- **Most likely slip:** withholding-table accuracy on D2, which silently pushes data gen into D3.

**Reject on execution risk: G — TrialMatch.** Eligibility criteria are free text with negation, temporal windows, lab ranges and cross-criterion conjunctions. Turning them into labels is an NLP research task, not a three-day one, and ClinicalTrials.gov gives you criteria text but no ground truth. A confident wrong match is the worst possible demo. F — TenderIQ fails for milder versions of the same reason (30k-token documents, 1,500 hand-annotated requirements, no time for a second attempt).

---

## 3. Anonymous peer review 1

**Strongest argument — Advisor C.** It is the only advisor whose argument is anchored in the dossier's own evidence rather than in plausibility. Reading CashSage's 1.3% → 100% as a *contamination signal* rather than a triumph reframes every simulator-based pitch in the set — including the one C then ranks first. Advisor D's premise (2) ("the label-generating process must not be runnable at inference") is the sharpest single instrument here, but it's a priori; C's is falsifiable against history. C's self-contradiction (ranks A first, then argues A loses to B) blunts it but doesn't break it.

**Fatal blind spot — Advisor A.** A's stated mitigation for PayStubGuard — "taxes are always correct, never an injected error" — is the project's undoing disguised as prudence. Withholding miscalculation is among the most common real payroll errors. By never injecting it, the data teaches the model that tax lines are always right, so a judge who uploads a stub with a wrong withholding gets a confident "clean." A also scores credits 6/8 and asserts one SFT run fits without ever pricing Forge document generation.

**Missing consideration.** All five treat the rubric as a problem statement, not a scorecard. Two near-guaranteed points go unbudgeted: criterion 4 rewards *visible, narrated* use of Forge/Blueprint/Expand/Invent/Visualize, and criterion 5 rewards the Kaggle+HF release, model card, and reproducibility — a free half-day every advisor allocates zero hours. Worse, Expand (242 languages) is Adaption's most distinctive product and nobody loads it on their winner. PayStubGuard in Spanish for California agricultural workers is unclaimed, and it turns a jurisdiction-scoped tool into "we localized on your stack."

**Bet: PayStubGuard.** A judge can verify a dollar figure by hand; IEP risks a ceiling effect where the base model already writes plausible goals, and no polish survives "you didn't get better."

---

## 4. Anonymous peer review 2

**Strongest argument — Advisor C.** C is the only advisor whose claims are checkable against the dossier's own numbers, and all three are load-bearing: the 1.3%→100% CashSage result reads as contamination, not triumph; the CPT/AMA licensing landmine disqualifies MedBill, which B scores 58 yet ranks fourth; and 1,250 credits funds one SFT run, not two. The kill thresholds are genuinely falsifiable. Defect: C's closing section argues "why A loses to B" while its own table ranks A first — but the underlying diagnosis survives that sloppiness.

**Fatal blind spot — Advisor E.** E contains no cost or schedule arithmetic, and its case rests on a distorted statistic: the dossier says 82M workers were *affected*, not that 82M "cannot check their own pay." From that it extrapolates "the verification layer for every payroll run in America," then awards A the council's top score (66) on a 50–66 spread too compressed to discriminate. That is a narrative, not a forecast — and chasing it starves the actual deliverable.

**Missing consideration — accountability.** B asks who is liable when LeaseLens is wrong, but nobody applies that question to the two finalists. IEP goals are not drafts: they become legally enforceable commitments for a disabled child, and FERPA means no real evaluation can appear in the demo, so the pitch rests on synthetic profiles no district has touched. A's audit tells a low-wage worker their employer broke the law; retaliation risk and the liability chain go unmentioned. And no one costed criterion 5 — the dual release and a shipped generator/seed/eval harness are what let a judge verify in five minutes without the builder present.

**Bet: PayStubGuard.** B's worst case (base models already write component-complete goals, leaving no measurable delta) is structural and unfixable in a week, while A's (live OCR failure, "isn't this a calculator?") is presentational and curable by pasting text and delegating arithmetic to a tool.

---

## 5. Chairman synthesis

### 5.1 Consensus

1. **PayStubGuard is the consensus winner.** It received 4 of 5 first-place votes and the highest mean score (63.6/80). It is the only idea that combines exact labels, a dataset that does not exist, a visceral dollar demo, and a genuine low-wage user.
2. **IEP Goal Compiler is the consensus second.** It received 2 of 5 second-place votes and the second-highest mean (58.6/80). It is the safest path to a finished, judged submission.
3. **The biggest methodological risk is synthetic-to-synthetic evaluation.** Every simulator/rules-engine idea must include an out-of-generator holdout and a base+tool baseline.
4. **The 7-day/1,250-credit constraint is binding.** DPO, multi-state, heavy annotation, and multi-document pipelines are out.
5. **The stack evidence and the release are judged criteria.** Budget for them.

### 5.2 Clashes

1. **Ceiling vs causal fit (A vs B).** Four advisors rank A first; the First Principles advisor ranks B first. A's model may be seen as a calculator wrapper; B risks a ceiling effect where the base model already writes plausible goals.
   - **Resolution:** reframe A as *layout-agnostic extraction + error localization + explanation*, with arithmetic delegated to a tool. Evaluate field extraction on unseen layouts, not just arithmetic. Keep B as the 24-hour pivot.
2. **Synthetic labels vs rubric labels.** A's labels are exact but generated; B's labels are rubric-based but human-defined.
   - **Resolution:** both need out-of-generator holdouts; A also needs a base+calculator baseline; B needs a base+engineered-prompt baseline.
3. **Impact vs defensibility (D vs H vs C).** D has the biggest impact story but is a rules engine in costume; H is verifiable but niche and has abundant public data; C is dominated by A and carries CPT licensing risk.
   - **Resolution:** none is recommended over A/B.

### 5.3 Blind spots caught by peer review

1. **Withholding errors cannot be skipped.** Inject them; validate the calculator against 20 hand-computed examples.
2. **Criteria 4 and 5 are unbudgeted.** Add half a day for stack evidence and the dual release/model card/reproducibility.
3. **Expand is underused.** Add Spanish localization for California agricultural workers; 20–30% of data + the letter; 30 Spanish holdouts; English/Spanish demo toggle.
4. **Accountability and ethics.** A's audit must say "not legal advice"; warn about retaliation; protect the worker's data. B's IEP goals are legally enforceable; require human review; use synthetic profiles only (FERPA).
5. **Judge verification.** Ship seed stubs, the eval harness, logs, and a one-command reproduction so a judge can verify without the builder.

### 5.4 Final recommendation

**Build PayStubGuard.**

**Non-negotiables:**
1. Out-of-generator holdout (30 stubs; independent generator or real/redacted) and a reported gap.
2. Inject withholding errors; validate the tax calculator against 20 hand-computed examples.
3. Reframe the model as extraction + error localization; use a Python calculator for arithmetic; report the base+tool baseline.
4. Spanish localization via Expand; English/Spanish demo toggle; 30 Spanish holdouts.
5. Budget half a day for stack evidence (Forge/Blueprint/Invent/Expand/AutoScientist/Visualize) and the dual release (HF + Kaggle, model card, repro).

**Pivot trigger:** by end of Day 2, if base + Python calculator reaches F1 ≥ 0.75 on 50 out-of-generator stubs, or the tuned-vs-base delta vanishes, pivot to **IEP Goal Compiler** and use its pre-built plan.

**Immediate next step:** confirm HackCulture registration and Adaption credits, freeze the audit schema and 12-error taxonomy, and build the simulator v0 for three error types.

---

## 6. Final ranking

| Rank | Idea | Mean /80 | Vote pattern |
|---:|---|---:|---|
| **1** | **PayStubGuard** | **63.6** | 4 first, 1 second |
| **2** | **IEP Goal Compiler** | **58.6** | 1 first, 2 second, 1 third |
| 3 | SchemeSaathi | 55.6 | 2 third |
| 4 | MedBill Auditor | 55.4 | — |
| 5 | TariffLens | 53.4 | 1 second, 2 third |
| 6 | LeaseLens | 49.6 | 1 second |
| 7 | TrialMatch | 46.2 | — |
| 8 | TenderIQ | 43.0 | — |

**Robustness:** PayStubGuard leads under equal weights, under a judging-criteria weighting, and under an impact-heavy weighting. IEP Goal Compiler only overtakes when feasibility and credit efficiency are weighted above ~40% of the total. The recommendation is therefore conditional on execution: if the 7-day plan slips, pivot to IEP.

---

## 7. Sources

See the main report's source list (§9) for the full citations. The council's evidence base includes:

- HackCulture event page and public event JSON [S1][S2]
- HackCulture blog [S3]
- Adaption docs: AutoScientist overview, supported models, Invent a Dataset, running AutoScientist, app walkthrough, FAQ [S4]–[S9]
- Prior winner write-ups: PolyChart, HelaLM, CashSage, scam-risk, Naos [S10]–[S14]
- Market/pain evidence: payroll, IEP, medical billing, schemes, leases, RFP, trials, HS [S15]–[S24]
- Agent Reach and Tavily research [S26][S27]
- last30days limited scan [S28]
- Council dossier and anonymized responses [S29]
- Peer reviews 1 and 2 [S30]
