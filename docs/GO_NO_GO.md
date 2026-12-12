# Stage 3 — Baseline & Go/No-Go

**Date:** 12 December 2026
**Decision:** **Conditional GO** — the dataset and harness are ready, but the **4B base + calculator** smoke test is still required before the paid training run.

---

## 1. What was measured

| Split | Rows | What it is |
|---|---:|---|
| `test_in` | 250 | Standard layout, same renderer as most training rows |
| `test_out` | 30 | **Adversarial layout** from a separate renderer (`simulator/adversarial.py`), never used in training |
| `clean_control` | 200 | 200 clean standard payslips for false-positive measurement |

The baseline is a deterministic regex parser (`src/payhaq/baseline/parser.py`) followed by the rule engine. It reads the **prompt text**, never the gold JSON.

The local LLM is **Qwen2.5-0.5B via Ollama**, JSON mode, temperature 0, 5 rows per split. It is a smoke harness, not the final 4B base model.

## 2. Results

| System | Split | JSON / parse | Field F1 | Finding F1 | Rupee MAE | Exact total | Clean FP |
|---|---|---:|---:|---:|---:|---:|---:|
| Rule engine on gold structured input | — | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `test_in` | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `clean_control` | 1.00 | 1.00 | n/a (no findings) | ₹0 | 1.00 | **0.00** |
| Regex parser + rule engine | `test_out` adversarial | **0.00** | **0.00** | **0.00** | **₹631.70** | 0.333 | 0.00 |
| Local Qwen2.5-0.5B | `test_in` | **0.00** | **0.00** | **0.00** | ₹1,158.82 | 0.80 | 0.00 |
| Local Qwen2.5-0.5B | `test_out` adversarial | **0.20** | **0.25** | **0.00** | ₹696.37 | 0.40 | 0.00 |
| 4B base + Python calculator | both | **pending** | pending | pending | pending | pending | pending |

**Reading the table:**

- The **standard template is too easy**. A regex parser solves it perfectly. That is template memorization, not evidence that the model is good.
- The **adversarial layout breaks the parser completely** (0% parse, 0% F1, MAE ₹631.70). That is the real extraction task.
- The **local 0.5B is too weak to be the base model**: 0/5 valid JSON on the clean split, 1/5 on the adversarial split, field F1 0.25, finding F1 0. It cannot justify a go decision.
- The **clean control** is 200 clean payslips; the regex parser returns zero findings and zero false positives. The clean path is solid.
- The **4B base + calculator** row is the missing evidence. It must be run on 5 rows of each split before launching AutoScientist.

## 3. Decision

**Conditional GO.** Proceed to Stage 4 preparation — upload the dataset, price the run, and build the eval harness — but **do not launch the paid AutoScientist run** until the 4B base + calculator smoke test is measured.

**Conditions:**

1. Run the 4B base model on **5 rows** of `test_in` and **5 rows** of `test_out`, with the Python calculator, and record JSON validity, field F1, finding F1, and rupee MAE.
2. If the 4B base + calculator already reaches **finding F1 ≥ 0.75 on the adversarial split**, the fine-tune may be decorative. In that case, narrow the claim to **field extraction on unseen layouts** and evaluate extraction separately, or reduce to three error types.
3. Train on the **mixed set**: 1,400 standard + 300 independent + 300 noisy `train` variant. Do **not** train on the adversarial renderer.
4. Report **in-generator**, **adversarial out-of-generator**, **clean control**, and **Hindi** numbers. A model that only wins on the standard template does not count.
5. If the tuned model cannot beat the regex parser on the adversarial parse/F1, narrow the claim and keep the rule engine as the reliable product path.

## 4. What would make us stop

- The 4B base + calculator already parses the adversarial layout at **F1 ≥ 0.75**, and the fine-tune cannot beat it after two iterations.
- The training run fails twice, or the credit spend exceeds 900 before a usable checkpoint.
- The adversarial set is judged unrepresentative and cannot be replaced with real/redacted payslips.

In any of those cases, **narrow to three error types** (PF, overtime, PT) and ship the strongest demo, rather than starting a new idea with five days left.

## 5. Next step

Run the 4B base + calculator smoke test on Adaption, then launch the first AutoScientist SFT run with the mixed training set. Full commands and decision gates: [`docs/ADAPTION-RUNBOOK.md`](ADAPTION-RUNBOOK.md).
