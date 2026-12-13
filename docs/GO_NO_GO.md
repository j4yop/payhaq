# Stage 3 — Baseline & Go/No-Go

**Date:** 12 December 2026
**Decision:** **GO** — the 4B proxy gate is measured: finding F1 is 0.286 clean / 0.0 adversarial, below the 0.50 threshold, so the fine-tune has a real job. The training run is already running (free with the voucher). The clean false-positive rate of 1.00 is a red flag; the tuned model must fix `pay_date`/Form V extraction, or the demo needs a deterministic fallback.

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

| System | Split | JSON / parse | Numeric-field F1 | Finding F1 | Rupee MAE | Exact total | Clean FP |
|---|---|---:|---:|---:|---:|---:|---:|
| Rule engine on gold structured input | — | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `test_in` | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `clean_control` | 1.00 | 1.00 | n/a (no findings) | ₹0 | 1.00 | **0.00** |
| Regex parser + rule engine | `test_out` adversarial | **0.00** | **0.00** | **0.00** | **₹631.70** | 0.333 | 0.00 |
| Local Qwen2.5-0.5B | `test_in` | **0.00** | **0.00** | **0.00** | ₹1,158.82 | 0.80 | 0.00 |
| Local Qwen2.5-0.5B | `test_out` adversarial | **0.20** | **0.25** | **0.00** | ₹696.37 | 0.40 | 0.00 |
| **Local Qwen3-4B proxy** | `test_in` | **1.00** | **1.00** | **0.286** | ₹0 | 1.00 | **1.00** |
| **Local Qwen3-4B proxy** | `test_out` adversarial | **0.80** | **0.919** | **0.00** | ₹696.37 | 0.40 | **1.00** |
| **Tuned Qwen3.5-4B** | local `test_in` | **1.00** | **1.00** | **1.00** | **₹0** | **1.00** | **0.00** |
| **Tuned Qwen3.5-4B** | local `test_out` | **1.00** | **0.988** | **0.952** | **₹3.56** | **0.933** | **0.00** |
| **Tuned Qwen3.5-4B** | local `clean_control` | **1.00** | **1.00** | n/a | **₹0** | **1.00** | **0.00** |

**Reading the table:**

- The **standard template is too easy**. A regex parser solves it perfectly. That is template memorization, not evidence that the model is good.
- The **adversarial layout breaks the parser completely** (0% parse, 0% F1, MAE ₹631.70). That is the real extraction task.
- The **local 0.5B is too weak to be the base model**: 0/5 valid JSON on the clean split, 1/5 on the adversarial split, numeric-field F1 0.25, finding F1 0. It cannot justify a go decision.
- The **clean control** is 200 clean payslips; the regex parser returns zero findings and zero false positives. The clean path is solid.
- The **local Qwen3-4B proxy** extracts the numeric fields very well (numeric-field F1 1.00 clean / 0.919 adversarial) but is weak at finding precision (finding F1 0.286 / 0.0) and at the admin fields: it missed `pay_date`, so Form V flags every clean payslip (clean FP 1.00). That is a real extraction gap the fine-tune must close. The tuned Qwen3.5-4B run has completed; the local MLX eval is the primary signal. The platform `best_win_rate` is not used because its generation cap is not exposed.

## 3. Decision

**Conditional GO.** Proceed to Stage 4 preparation — upload the dataset, price the run, and build the eval harness — but **do not launch the paid AutoScientist run** until the 4B base + calculator smoke test is measured.

**Conditions:**

1. The 4B proxy gate is measured: numeric-field F1 1.00/0.919, finding F1 0.286/0.0, clean FP 1.00. Proceed with the SFT run.
2. If the tuned model does not beat the base on finding F1 and does not reduce the clean FP, narrow the claim to **field extraction on unseen layouts** and add a deterministic `pay_date`/Form V fallback.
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

## 6. Post-training update (13 December)

- The Qwen3.5-4B SFT run **succeeded**: 3/3 iterations, eval loss `0.0134`, 92 steps, adapter downloadable (162 MB).
- The platform reported a 100–0 base-vs-adapted win chart (`best_win_rate: 0.0`). That number is not used as the primary signal: it is a binary judge result, and its rubric and generation cap are not exposed. The local rule-engine eval measures the extraction/audit task directly.
- The local MLX eval (`scripts/eval_tuned_mlx.py`) loads the 4-bit base, attaches the PEFT adapter, generates with a 1100-token cap, and audits with the same rule engine. It reports numeric-field F1, finding F1, rupee MAE, exact total, JSON validity, clean FP, and `pay_date` accuracy.
- **Decision rule:** if the tuned model beats the regex parser on `test_out` field extraction and reduces clean FP, wire it into the demo as an optional extractor. If it does not, keep the rule engine as the production path and report the measured gap in the model card. Do not claim a win the eval does not show.
