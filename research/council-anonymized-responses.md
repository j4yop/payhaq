# Anonymized Council Responses

**Question:** Which of the eight ideas in the dossier is most likely to win the Adaptive Intelligence Challenge 2026, given ~7 days, 1,250 credits, a solo builder, a 4B–9B model, and a live, correct demo? Rank the ideas, score them, and name the top 3.

**Dossier:** `/Users/jaygopal/research/aic-2026/ideas-dossier.md`

---

## Advisor A

**Ranking:** 1) PayStubGuard, 2) IEP Goal Compiler, 3) SchemeSaathi (scoped to 45 central schemes).

**Key argument:** Budget reality is ~78 builder-hours. PayStubGuard has the best ceiling per unit of work: one bounded artifact (the payroll simulator) emits every label and dollar delta, concentrating execution risk in a single testable Python file rather than spreading it across annotation. Cut scope to six error types and keep taxes correct-but-never-wrong. IEP is the cheapest path to a finished submission — text-only, deterministic rules-based eval, two-minute demo — but may score lower on measurable improvement because base models already write plausible goals. SchemeSaathi, hard-scoped to 45 schemes, has real impact and a free Hindi checkbox via Expand, but rule encoding is a single point of failure. Reject TrialMatch on execution risk: criteria parsing, patient synthesis, and matching in series, with unauditable labels, in a medical context. TenderIQ fails for milder versions of the same reason.

**Scores (BaseΔ/Data/Impact/Stack/Demo/7-day/Credits/Defens):** A 9/9/8/9/9/7/6/8 = 65; B 6/7/8/9/8/9/9/6 = 62; C 9/9/9/8/9/3/5/8 = 60; D 8/8/9/9/8/6/8/6 = 62; E 6/5/7/7/7/4/7/4 = 47; F 6/6/7/6/6/3/4/5 = 43; G 6/6/9/5/6/2/4/5 = 43; H 6/3/6/5/7/9/9/4 = 49.

**Most likely slip for A:** withholding-table accuracy, which silently pushes data generation into D3. Mitigation: taxes are always correct, never an injected error.

---

## Advisor B

**Ranking:** 1) PayStubGuard, 2) LeaseLens, 3) TariffLens.

**Key argument:** The clearest problem in the set is "your paycheck is short, here is the dollar amount." A judge needs zero domain education. The simulator yields exact dollar labels — the only labels a 4B can learn and a judge can check. Scope to California; "50 states" loses the week. LeaseLens is the most locally legible idea for an Indian judge: output is a quote, not a paraphrase, and quotes earn trust; the trap is tone — flag and draft, never rule; ClauseClear means the bar is "better on Indian law," not "first." TariffLens has the coldest audience but the cleanest verification: base confidently wrong, tuned right, three alternatives with duty deltas — a ten-second reveal. Its originality is weak because the 1M-row corpus exists; the contribution is the held-out set and abstention behavior.

**Scores:** A 9/8/8/8/9/7/8/8 = 65; C 8/8/9/8/9/4/7/5 = 58; E 7/7/8/7/8/6/8/6 = 57; H 8/6/7/7/7/7/7/6 = 55; D 7/6/9/9/6/6/8/4 = 55; B 7/6/7/8/4/9/8/6 = 55; G 8/7/9/7/5/4/6/5 = 51; F 6/5/7/6/4/5/6/3 = 42.

**First skeptical question for A:** "You generated the errors — of course you find them. What's your false-positive rate on a clean stub?" For E: "That's a legal opinion from a 4B model. Who's liable when it's wrong, and why isn't this ClauseClear?" For H: "One in eight wrong is still wrong. Why would a broker trust this over a tariff lookup?"

**Warning:** Six of eight ideas are the same product — document in, audit table out, letter attached. By the second pitch, judges will feel the template. The room is probably Indian; that re-prices the US-centric ideas.

---

## Advisor C

**Ranking:** 1) PayStubGuard, 2) IEP Goal Compiler, 3) SchemeSaathi.

**Key argument:** Every idea shares one structural weakness: **synthetic-to-synthetic evaluation**. Generate labels with your own simulator/rules engine, tune on them, test on held-out rows from the same generator — that proves memorization of the generator, not task competence. CashSage's 1.3% → 100% is a contamination signal, not a triumph. Any idea that cannot produce 20–30 *out-of-generator* holdouts is one judge question away from collapsing. Second: the deadline is 7 days, and 1,250 credits buys roughly one SFT run with 2 iterations at 2–3k rows. Any idea needing two training rounds or >3 days of data construction is a non-starter.

PayStubGuard is the only idea where the label is arithmetic-exact, the governing law is public domain (FLSA, CA Labor Code — no CPT/AMA licensing landmine), and the dataset genuinely does not exist publicly. It has a real reasoning core: whether a meal premium was owed depends on shift length *and* whether a meal was recorded. The simulator is a 2-day build. IEP ships, but its dataset originality is near zero (public goal banks) and a competent base model already hits high component-completeness — the ceiling effect will eat criterion 1. SchemeSaathi has the best impact story and legitimately uses Expand, but extracting enforceable rules from 2,066 schemes solo in 3 days is fantasy.

**Scores:** A 8/9/8/7/7/7/7/7 = 60; B 4/4/8/8/8/9/8/3 = 52; C 7/8/8/7/6/4/6/5 = 51; D 6/6/9/9/6/3/6/6 = 51; H 6/3/5/6/7/8/8/5 = 48; E 6/5/6/6/6/5/6/3 = 43; G 6/5/9/6/5/3/4/4 = 42; F 5/6/5/5/5/3/4/4 = 37.

**Kill criteria:** A — if base F1 > 0.5 on a 50-row smoke set, task too easy; if tuned F1 < 0.30 after iteration 2, abandon. B — if base hits >85% component completeness on 30 held-out profiles at iteration 1, there is no measurable improvement; pivot to error *repair*. D — if 150 random extracted rules cannot be hand-verified at >90% accuracy by end of day 3, the labels are noise; stop.

**Why A loses to B:** Judges score "did the model get better" faster than "was the problem hard." A shows a messy multi-metric story through a fragile PDF path; B shows one crisp rules-based number through a demo that cannot break. If A's OCR slips once live, or a judge asks "isn't this just a calculator?", B wins by default.

---

## Advisor D

**Ranking:** 1) IEP Goal Compiler, 2) PayStubGuard, 3) TariffLens.

**Key argument:** SFT on 1k–3k rows reliably teaches format, policy, and local judgment. It does not teach lookup tables or multi-step arithmetic. Rank on three premises: (1) labels are script-verifiable, (2) the process that produced the labels cannot be run at inference, (3) the skill is in-distribution for a 4B. Any idea failing (2) is a tool-call app with a model bolted on.

IEP is the only idea passing all three. No oracle emits a compliant, individualized goal — ground truth is a *rubric* applied to generative text, which is exactly what SFT does well. The base 4B fails structurally: vague goals, missing baselines. 1.5k profile→goal pairs is in-distribution. Text-only means no OCR, no PDF rendering, no arithmetic — all seven days go to data quality and eval.

PayStubGuard has the highest ceiling and the most visceral demo, but it fails premise (2) as stated: given hours and rates, a Python payroll engine computes the audit at inference. The defensible reframe: the model does *layout-agnostic extraction and error localization*, arithmetic delegated to a tool. Conditionally #1. TariffLens is the most intellectually honest — HS classification is irreducibly semantic, labels are exact official codes — but 2k rows cannot cover 5,000+ codes, and base models are already decent. Viable only scoped to one chapter.

**Scores:** B 8/7/9/7/8/9/9/6 = 63; A 9/8/9/7/9/6/7/7 = 62; H 7/6/7/6/8/6/8/7 = 55; D 8/5/10/8/7/5/6/3 = 52; C 8/7/8/6/8/5/5/5 = 52; E 6/6/7/6/7/6/7/4 = 49; G 6/6/9/5/6/4/5/3 = 44; F 6/6/7/5/6/4/5/4 = 43.

**One-day falsifiers:** B — 60 held-out profiles; base zero-shot vs. maximally engineered prompt with all five components + 3 exemplars; if engineered prompt ≥85% completeness and ≥4.0/5 measurability, abandon. A — build two independent generators; eval on 50 stubs from generator B with base + prompt + Python calculator; if base+tool F1 ≥0.75, or the tuned-vs-base delta vanishes when the calculator is available, the fine-tune is decorative. H — pick HS 84/85; 200 descriptions absent from HSBench/HSCodeComp; if base top-3 ≥80% in-chapter, ceiling too low.

**Most likely costume:** SchemeSaathi — eligibility is a total function of the structured profile; the rules engine can be re-run at inference; strip the model and the product still works. Runner-up: MedBill, where the simulator is a toy fee schedule and the eval grades the model against the builder's own simplification.

---

## Advisor E

**Ranking:** 1) PayStubGuard, 2) TariffLens, 3) IEP Goal Compiler.

**Key argument:** PayStubGuard is the only idea where the seven-day artifact is a *business asset*, not a demo. A payroll simulator that emits exact dollar labels is a jurisdiction-parameterized rules engine generating infinite ground truth. CashSage proved the judges reward this pattern, but PayStubGuard points it at a bigger, angrier user: 82M US workers who cannot check their own pay. If it succeeds wildly, it becomes the verification layer for every payroll run in America — an audit API between workers and ADP/Gusto/Rippling, and a wage-theft screening tool states buy. The demo has a dollar figure a judge can verify by hand.

TariffLens is the best wedge everyone will underrate because "niche B2B." HS classification is the front door to landed cost, FTA qualification, Section 301/232 exposure, and duty drawback. Every output converts to money, and the hierarchy turns a 10,000-class problem into three verifiable 4B-sized steps. The compounding asset is the CROSS binding-rulings corpus plus a date-versioned tariff schedule. IEP is the risk-adjusted pick and the best "Adaption values" story: 8.2M IDEA students, 45-state teacher shortage, and a domain where open weights matter because student data cannot leave the district. Lowest feasibility risk, so most likely to ship polished. Risk: Goalbook exists, and base models are improving at "write a SMART goal" fast.

**Scores:** A 9/8/8/8/9/8/8/8 = 66; B 8/7/8/8/8/9/9/4 = 61; H 8/8/7/7/8/7/8/7 = 60; D 7/7/9/9/8/6/7/5 = 58; C 8/7/9/7/8/5/6/6 = 56; E 7/6/6/7/8/6/8/4 = 52; G 7/6/9/7/7/4/6/5 = 51; F 7/6/7/7/7/4/6/6 = 50.

**Expansion paths:** A → payroll-verification API for HR/fintech + state labor-agency wage-theft screening; each new state is a config file. H → landed-cost copilot for cross-border sellers/brokers; the rulings + dated tariff corpus must be maintained forever, which repels competitors. B → district compliance layer (goal quality, progress monitoring, audit trail), then the measurability rubric generalizes to 504 plans, BIPs, and therapy plans.

**Most underrated:** H. Classification is the cheapest wedge into trade compliance, where a wrong code is a $40k penalty, not an inconvenience. D runner-up: the only idea that uses Expand as a load-bearing feature.
