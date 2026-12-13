# PayHaq — Stage-Wise Build Workflow

> **Progress (13 Dec 2026):** Stages 0–3 complete. Stage 2: 2,000 mixed training rows, 250 dev, 250 in-generator test, 30 adversarial out-of-generator, 200 clean controls, 0 validation errors. Stage 3 gate: **GO**; the 4B proxy has real extraction gaps. Stage 4 SFT completed 3/3 iterations (eval loss `0.0134`, adapter downloaded); the local tuned eval is done: adversarial finding F1 0.952, in-generator 1.00, clean control 0 false positives. Stage 5 demo is live permanently at https://payhaq-site.vercel.app/app.html (browser/Pyodide); the full Gradio demo is the temporary share. Stage 6: HF adapter and GitHub release are public; Kaggle credentials are the remaining optional gap. The original day-by-day plan below is kept as the build record; the current checklist is [`CHECKLIST.md`](CHECKLIST.md).

**Today:** 11 December 2026
**Submission window:** 10–17 December 2026, 11:59 PM IST
**Target submission:** **16 December 2026** (leave 17 Dec as buffer only)
**Builder:** solo
**Budget:** 1,250 Adaption credits, ₹0 cash spend
**Repo:** `github.com/j4yop/payhaq` (private during build; make public at submission)

---

## 0. The shape of the build

```text
Stage 0  Setup & compliance            (11 Dec, 2–3h)
Stage 1  Rule pack, schema, gold set   (11 Dec, 4–6h)
Stage 2  Simulator & dataset           (12 Dec, 8–10h)
Stage 3  Baseline & go/no-go           (12 Dec, 2–3h)
Stage 4  Model training & eval         (13–14 Dec, 8–10h)
Stage 5  Demo & evidence pack          (15 Dec, 6–8h)
Stage 6  Open release                  (16 Dec, 4–5h)
Stage 7  Submission                    (16 Dec, 2–3h)
Stage 8  Buffer                        (17 Dec, only if needed)
```

**Critical path:** rules → simulator → dataset → baseline → training → demo → release → submit.

**Non-negotiable:** the model must be evaluated on **out-of-generator payslips**. Synthetic-to-synthetic evaluation proves generator memorization, not task competence.

---

## Stage 0 — Setup & compliance

**Goal:** a clean repo, working environment, accounts, and a green CI pipeline.

**Tasks:**
- [x] Create the GitHub repo `j4yop/payhaq` (private).
- [x] Scaffold `src/payhaq`, `tests`, `docs`, `samples`, `.github/workflows`.
- [x] Add MIT license, `.gitignore`, `.env.example`, `pyproject.toml`.
- [x] Add the rule-engine and simulator tests.
- [ ] Confirm HackCulture registration and Adaption credits (1,000 + 250).
- [ ] Create a local `.env` from `.env.example` (never commit).
- [ ] Create GitHub labels: `stage`, `go-no-go`, `blocked`, `submission`.
- [ ] Create GitHub issues for Stages 1–7 (one issue per stage, checklist copied from this doc).
- [ ] Run `pytest -q` locally; confirm CI green on push.
- [ ] Protect `main`: require PR + passing CI (solo, but keeps the history clean).

**Deliverables:** repo, CI, labels, issues, local env.

**Acceptance:** `pytest -q` passes; `gh workflow list` shows CI; `git status` clean.

**Commands:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
gh repo view j4yop/payhaq --web
```

**Risk:** Adaption credits not active. Check the balance before Stage 4; if missing, contact `support@hackculture.in` immediately.

---

## Stage 1 — Rule pack, schema, gold set

**Goal:** a trustworthy rule pack, a 20-case gold set, and 5 hand-computed spot checks that the whole build is measured against.

**Tasks:**
- [x] Define `Payslip`, `Finding`, `Audit` in `src/payhaq/schema.py`.
- [x] Implement PF, ESI, Karnataka PT, overtime, minimum wage, Form V.
- [x] Implement the deterministic audit engine.
- [x] Add unit tests for each rule.
- [x] Add 20 deterministic gold cases in `tests/gold_cases.py` (10 clean, 10 error including combined).
- [x] Add 5 hand-computed spot checks in `tests/test_hand_gold.py`.
- [x] Add a gold-set test that asserts the exact finding type and rupee delta.
- [x] Freeze the v0 error taxonomy: PF wrong base, ESI wrongly deducted, PT wrong, overtime not 2×, unauthorised deduction, Form V missing.
- [x] Write `docs/RULES.md` with the exact citations and the date-versioned constants.
- [x] Note the **rules the model must not do**: arithmetic, tax tables, statutory ceilings. The model extracts and localizes; the engine calculates.

**Deliverables:** rule engine, 20 gold cases, 5 hand-computed checks, `docs/RULES.md`.

**Acceptance:** 20/20 gold payslips produce the expected finding type and delta; `pytest` green.

**Time:** 4–6 hours.

**Risk:** the minimum-wage table is illustrative. Mark it clearly; do not present it as legal advice. For the hackathon, use the "Shops and Commercial Establishments" rates and a fixed zone/skill.

---

## Stage 2 — Simulator & dataset

**Goal:** 2,000 training rows, 250 dev, 250 in-generator test, 30 out-of-generator, 200 clean controls, 300–500 Hindi rows.

**Tasks:**
- [x] Build profiles, payroll calculator, error injector, renderer.
- [x] Generate three inspectable samples.
- [ ] Add a second renderer template (compact) for out-of-generator tests.
- [ ] Generate the full dataset:
  ```bash
  python scripts/generate_dataset.py --rows 2000 --out data/train.jsonl --clean-out data/clean.jsonl
  python scripts/generate_dataset.py --rows 250 --out data/dev.jsonl --template standard --seed 7
  python scripts/generate_dataset.py --rows 250 --out data/test_in.jsonl --template standard --seed 11
  python scripts/generate_dataset.py --rows 30 --out data/test_out.jsonl --template compact --seed 13
  ```
- [ ] Hand-check 20 random rows against the rule engine.
- [ ] Build the out-of-generator set: 30 real/redacted payslips or a second independent generator. **Do not use the same renderer.**
- [ ] Add 300–500 Hindi rows via Adaption Expand (or a translated sample of the training set).
- [ ] Upload the dataset to Adaption; run Visualize; save two charts (error-type distribution; clean vs error).
- [ ] Write `docs/DATA_CARD.md` with provenance, schema, splits, limitations, and the synthetic-data disclosure.

**Deliverables:** `data/*.jsonl`, data card, Visualize screenshots.

**Acceptance:** 2,000 rows; 25% clean; all six error types present; 30 out-of-generator rows; data card complete.

**Time:** 8–10 hours.

**Risk:** the out-of-generator set is the hardest part. If real payslips are unavailable, use a **second independent generator** with a different layout and different rounding. Report the gap honestly.

---

## Stage 3 — Baseline & go/no-go

**Goal:** know whether the fine-tune can beat the strongest baseline **before** spending training credits.

**Tasks:**
- [ ] Run the rule engine on the 250 in-generator test set; record F1, rupee MAE, exact total, clean false-positive rate.
- [ ] Run the base model (Qwen3.5-4B or Gemma 3 4B) on 50 payslips with the same prompt; record **field-extraction F1** and **finding F1**.
- [ ] Run the **base + Python calculator** baseline on the same 50; record the same metrics.
- [ ] Run the tuned-model smoke test after Stage 4 begins; compare.
- [ ] Write the go/no-go note in `docs/GO_NO_GO.md`.

**Go/no-go rule:**
- **Proceed** if the base model's **field-extraction F1 < 0.70** or its **finding F1 < 0.50** on the 50-row smoke set. There is room for a fine-tune to add value.
- **Narrow** if the base is strong on arithmetic but weak on extraction: keep the model as an extractor, keep the calculator, and evaluate extraction separately.
- **Pivot** only if the base model is strong on **both** extraction and findings (F1 ≥ 0.75 with the calculator). With 6 days left, the realistic pivot is to **narrow to three error types** or switch to the IEP Goal Compiler, not to start a new multi-week idea.

**Deliverables:** baseline table, go/no-go note.

**Acceptance:** a one-page table with base, base+calculator, and rule-engine numbers; a written decision.

**Time:** 2–3 hours.

---

## Stage 4 — Model training & evaluation

**Goal:** a tuned 4B LoRA that beats the base on held-out and out-of-generator payslips.

**Tasks:**
- [ ] Create the Adaption dataset from `data/train.jsonl` (prompt/completion columns).
- [ ] Run `datasets.adapt(..., estimate=True)` first; record the credit estimate.
- [ ] Launch AutoScientist:
  - model: `Qwen/Qwen3.5-4B` (or `google/gemma-3-4b-it`)
  - method: instruction (SFT)
  - rows: 2,000
  - `max_iterations=2`
  - `target_win_rate=0.70`
  - LoRA, default rank
- [ ] Wait for completion; inspect `best_win_rate`, loss, iteration count.
- [ ] Evaluate on `test_in.jsonl` and `test_out.jsonl`:
  - finding F1
  - error-type accuracy
  - rupee MAE
  - exact total match
  - JSON validity
  - clean false-positive rate
  - field-extraction F1
- [ ] Error analysis: which error types are missed? Add 100–300 rows for the weak types.
- [ ] Run 2 only if the first run is weak and credits remain (budget ≤ 600 total training).
- [ ] Download the best checkpoint; record the model card metadata.

**Deliverables:** tuned LoRA, eval table, error analysis, model card draft.

**Acceptance:** tuned model beats base on at least **finding F1** and **field-extraction F1** on the held-out set; out-of-generator gap is reported; total credit spend ≤ 900.

**Time:** 8–10 hours across 13–14 Dec.

**Risks:**
- Base+calculator too strong → the model's value is extraction, so evaluate extraction separately.
- Credits run out → 4B, 2 iterations, no DPO.
- Training takes longer than expected → start by 13 Dec noon; do not wait for a perfect dataset.

---

## Stage 5 — Demo & evidence pack

**Goal:** a live demo a judge can use in under two minutes, with a correct, inspectable output.

**Tasks:**
- [ ] Wire the tuned model (or the rule-engine baseline, if the model is not ready) into `src/payhaq/demo/app.py`.
- [ ] Add three sample payslips: clean, PF error, overtime error.
- [ ] Add a **Hindi/English toggle** for the audit summary and the letter.
- [ ] Add **PII redaction** (mask PAN, UAN, bank account) before display.
- [ ] Add the **evidence pack**: audit table + citations + "ask HR" letter + deadline.
- [ ] Add a **clean-payslip** verification mode.
- [ ] Test logged out on a phone-sized screen; latency < 15s.
- [x] Record a 34.6-second video: problem → paste → finding → letter → release.

**Deliverables:** Gradio app, 3 samples, video, demo script.

**Acceptance:** a judge can pick a sample, see the rupee figure, open the rule citation, and copy the letter; no login; no crash.

**Time:** 6–8 hours.

**Risk:** PDF parsing. Use pre-loaded samples and pasted text; do not depend on the judge's file.

---

## Stage 6 — Open release

**Goal:** a release a judge can verify without you.

**Tasks:**
- [ ] Hugging Face model repo: LoRA weights, model card, inference example.
- [ ] Kaggle model/dataset: mirrored weights/dataset, model card, link to HF.
- [ ] GitHub release: tag `v0.1.0`, source, simulator, eval harness, demo.
- [ ] Model card: intended use, limitations, training data, eval, license, ethical considerations.
- [ ] Data card: synthetic data, schema, splits, provenance, limitations.
- [ ] One-command reproduction: `make install && make test && make samples && make demo`.
- [ ] Test every link logged out.
- [ ] Add the repo link to the submission.

**Deliverables:** HF, Kaggle, GitHub release, model card, data card, repro.

**Acceptance:** all links public; model card and data card complete; a fresh clone can run the demo.

**Time:** 4–5 hours.

**Risk:** gated/private links. Test logged out; do not rely on the Hugging Face UI being logged in.

---

## Stage 7 — Submission

**Goal:** submit early, with a complete, verifiable package.

**Tasks:**
- [ ] Write the idea description: problem, user, dataset, model, eval, impact, links.
- [ ] Add the Kaggle and Hugging Face links (required).
- [ ] Add GitHub, video, and any social links (optional).
- [ ] Check the submission aligns with the single theme.
- [ ] Screenshot the confirmation.
- [ ] Submit by **16 December**, not 17 December.

**Deliverables:** submitted entry, confirmation screenshot.

**Acceptance:** submission accepted; all links work logged out; no edits needed.

**Time:** 2–3 hours.

---

## Stage 8 — Buffer (17 Dec)

Use only for:
- a broken link,
- a last-minute model card fix,
- a demo deployment issue.

**Do not** start a new feature, a new state, or a new tax module on 17 Dec. The deadline is 11:59 PM IST.

---

## 1. Git workflow

- `main` is the stable branch; every stage gets a `feat/stage-N-*` branch.
- One PR per stage; squash merge; CI must pass.
- Commit messages: `stage-1: add PF/ESI/PT rule pack`, `stage-2: generate 2k rows`, etc.
- Issues: one per stage, with the checklist from this doc.
- Tags: `v0.1.0` at release.
- Never commit `.env`, real payslips, model weights, or generated data.

```bash
git checkout -b feat/stage-1-rule-pack
git add .
git commit -m "stage-1: freeze rule pack and gold set"
git push -u origin feat/stage-1-rule-pack
gh pr create --fill
```

---

## 2. Daily rhythm

| Time | Work |
|---|---|
| 09:00–09:30 | Review the stage checklist; pick the one critical-path task. |
| 09:30–13:00 | Build the critical path (rules, simulator, training, demo). |
| 13:00–14:00 | Break. |
| 14:00–18:00 | Continue; run tests; commit. |
| 18:00–19:00 | Eval/measure; update the issue; note blockers. |
| 19:00–20:00 | Parallel work: model card, docs, video script. |

**Rule:** if a task is not on the critical path and the stage gate is at risk, cut it.

---

## 3. Scope cuts if behind

| If behind by | Cut |
|---|---|
| End of 12 Dec | 6 error types instead of 10; 1,500 rows; no Hindi. |
| End of 13 Dec | One training run, 2 iterations; no second run. |
| End of 14 Dec | Rule-engine demo instead of model demo; model card still required. |
| End of 15 Dec | No video; use a 60-second screen recording. |
| 16 Dec | Submit the core audit + model + release; drop the tax module. |

**Never cut:** out-of-generator eval, model card, Kaggle + HF links, the live demo, the submission.

---

## 4. Definition of done

- [ ] A judge can open the demo, pick a payslip, and see a rupee finding with a citation.
- [ ] The tuned model beats the base on at least one headline metric, with the out-of-generator gap disclosed.
- [ ] HF and Kaggle links are public and logged-out tested.
- [ ] Model card, data card, and reproducibility are complete.
- [ ] The submission is in by 16 Dec.
- [ ] The repo is public at submission (or the relevant release artifacts are public).

---

## 5. Risk register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Adaption credits missing | Low | High | Check today; contact support. |
| Base+calculator too strong | Medium | High | Evaluate extraction separately; narrow to 3 error types. |
| Out-of-generator set too weak | Medium | High | Build a second independent generator; report the gap. |
| Training takes too long | Medium | High | Start by 13 Dec noon; 4B, 2 iterations. |
| PDF parsing fails | Medium | Medium | Pre-loaded samples; pasted-text fallback. |
| Demo deployment fails | Low | Medium | Local Gradio + HF Space fallback; record a video. |
| Scope creep (tax module, states) | High | High | Freeze Karnataka + 6 errors; tax module only if D1–D3 are green. |
| Legal accuracy | Medium | High | Date-versioned rules; “not legal advice”; cite the source. |
