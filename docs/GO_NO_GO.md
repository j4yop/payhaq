# Stage 3 — Go/No-Go Decision

**Date:** 12 December 2026
**Decision:** **GO** — proceed to Stage 4 with an extraction-focused evaluation.

---

## 1. What was measured

Two splits:

- **`test_in.jsonl`** — 250 standard-layout payslips, same renderer as training.
- **`test_out.jsonl`** — 30 **noisy, unseen-layout** payslips: different labels, field order, and amount formats. The noisy renderer has a `train` variant (seen) and a `test` variant (held out).

The baseline is a deterministic regex parser (`src/payhaq/baseline/parser.py`) followed by the rule engine. It reads the **prompt text**, never the gold JSON.

## 2. Results

| System | Split | Parse success | Field accuracy | Finding F1 | Rupee MAE | Exact total | Clean FP |
|---|---|---:|---:|---:|---:|---:|---:|
| Rule engine on gold structured input | — | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `test_in` (standard) | 1.00 | 1.00 | 1.00 | ₹0 | 1.00 | 0.00 |
| Regex parser + rule engine | `test_out` (noisy, unseen) | **0.00** | **0.00** | **0.00** | **₹1,113.95** | 0.30 | 0.00 |
| Local Ollama 0.5B (base LLM) | `test_in` / `test_out` | pending | pending | pending | pending | pending | pending |

**Reading the table:**

- The **standard template is too easy**. A regex parser solves it perfectly. That is not evidence that the model is good; it is evidence that the template is memorizable.
- The **unseen noisy layout breaks the parser completely** (0% parse, 0% F1). That is the real extraction task the model must learn.
- The **rule engine is not a model baseline**; it is the deterministic arithmetic backstop. It should remain perfect on structured input.
- The **base LLM row is pending** because the local Ollama download is still in progress. Run it before spending Adaption credits; if it is slow, use 5 rows per split.

## 3. Decision

**Proceed to Stage 4.** The model's job is not to do arithmetic; it is to extract fields and localize errors from layouts the regex parser cannot read. The rule engine remains the final calculator and citation source.

**Conditions:**

1. Run the local base LLM smoke test on **5 rows** of `test_in` and **5 rows** of `test_out` before launching AutoScientist. Record JSON validity and F1.
2. Train on the **mixed set**: 1,400 standard + 300 independent + 300 noisy (`train` variant). Do not train on the `test` noisy variant.
3. Report **in-generator**, **out-of-generator**, and **clean false-positive** numbers. A model that only wins on the standard template does not count.
4. If the tuned model cannot beat the regex parser on the **noisy** parse/F1, narrow the claim to “extraction on unseen layouts” and keep the rule engine as the product's reliable path. Do not claim a general extraction win.

## 4. What would make us stop

- The base LLM already parses the noisy layout at **F1 ≥ 0.75** with a calculator, and the fine-tune cannot beat it after two iterations.
- The training run fails twice, or the credit spend exceeds 900 before a usable checkpoint.
- The noisy test set turns out to be unrepresentative of real payslips and cannot be improved with real/redacted samples.

In any of those cases, **narrow to three error types** (PF, overtime, PT) and ship the strongest demo, rather than starting a new idea with six days left.

## 5. Next step

Run the base LLM smoke test, then launch the first AutoScientist SFT run with the mixed training set.
