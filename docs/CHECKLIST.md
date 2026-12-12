# PayHaq — Daily Checklist

> **Progress (12 Dec 2026):** Stage 0–1 done. Stage 2 done: 2,000 mixed training rows, 250 dev, 250 in-generator test, 30 adversarial out-of-generator, 200 clean controls, 0 validation errors. Stage 3 regex baseline done: 100% on the clean template, 0% on the adversarial layout. The **4B base + calculator** smoke test is still pending; training starts only after it.

**Target submission:** 16 December 2026. **Deadline:** 17 December 2026, 11:59 PM IST.

---

## 11 Dec (today) — Stage 0 + Stage 1

- [ ] Confirm HackCulture registration.
- [ ] Confirm Adaption credits (1,000 + 250).
- [ ] `pytest -q` green.
- [ ] CI green on GitHub.
- [ ] Create labels + issues for Stages 1–7.
- [x] Add 20 gold cases + 5 hand-computed spot checks.
- [x] Add gold-set tests.
- [ ] Freeze the v0 error taxonomy (6 types).
- [ ] Write `docs/RULES.md`.
- [ ] Commit + push.

## 12 Dec — Stage 2 + Stage 3

- [ ] Generate 2,000 train rows.
- [ ] Generate 250 dev + 250 in-generator test.
- [ ] Generate 30 out-of-generator rows (second generator).
- [ ] Generate 200 clean controls.
- [ ] Add 300–500 Hindi rows.
- [ ] Hand-check 20 random rows.
- [ ] Upload to Adaption; run Visualize.
- [ ] Write `docs/DATA_CARD.md`.
- [ ] Run base model on 50 rows.
- [ ] Run base + calculator baseline.
- [ ] Write `docs/GO_NO_GO.md`.
- [ ] Commit + push.

## 13 Dec — Stage 4 (run 1)

- [ ] Create Adaption dataset; `estimate=True`.
- [ ] Launch AutoScientist SFT (4B, 2 iterations, target 0.70).
- [ ] Build the eval harness while training runs.
- [ ] Evaluate run 1 on `test_in` + `test_out`.
- [ ] Error analysis: list missed error types.
- [ ] Commit + push.

## 14 Dec — Stage 4 (run 2 + eval)

- [ ] Add 100–300 rows for weak types.
- [ ] Run 2 (only if credits remain).
- [ ] Final eval table.
- [ ] Download best checkpoint.
- [ ] Draft `docs/MODEL_CARD.md`.
- [ ] Commit + push.

## 15 Dec — Stage 5 (demo)

- [ ] Wire model or rule engine into Gradio.
- [ ] Add 3 samples.
- [ ] Add Hindi/English toggle.
- [ ] Add PII redaction.
- [ ] Add evidence pack + ask-HR letter.
- [ ] Test logged out, phone-sized.
- [ ] Record 90-second video.
- [ ] Commit + push.

## 16 Dec — Stage 6 + Stage 7 (release + submit)

- [ ] Publish HF model + model card.
- [ ] Publish Kaggle model/dataset.
- [ ] Tag GitHub `v0.1.0`.
- [ ] Test every link logged out.
- [ ] Write idea description.
- [ ] Submit on HackCulture.
- [ ] Screenshot confirmation.
- [ ] Make the repo public (if using it in the submission).

## 17 Dec — Buffer only

- [ ] Fix a broken link.
- [ ] Fix a demo deployment issue.
- [ ] Do **not** add features.
- [ ] Deadline 11:59 PM IST.
