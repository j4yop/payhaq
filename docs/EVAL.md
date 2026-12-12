# PayHaq Evaluation Protocol

**Goal:** prove that the tuned model beats the base model on a task the judge can verify, and that the result survives an out-of-generator test.

---

## 1. Splits

| Split | Rows | Purpose |
|---|---:|---|
| Train | 2,000 | SFT |
| Dev | 250 | Error analysis |
| Test (in-generator) | 250 | Held-out, same renderer |
| Test (out-of-generator) | 30 | Independent renderer or real/redacted payslips |
| Clean control | 200 | False-positive rate |
| Hindi sample | 300–500 | Bilingual evaluation |

**Rule:** the out-of-generator set must not be produced by the same renderer as the training data.

---

## 2. Metrics

| Metric | Definition | Target |
|---|---|---|
| **Finding F1** | Micro-F1 over error types | ≥ 0.70 |
| **Error-type accuracy** | Exact match on the taxonomy label | ≥ 0.75 |
| **Rupee MAE** | Mean absolute error on `total_underpayment` | ≤ ₹250 |
| **Exact total** | Share of payslips with the exact total | ≥ 0.60 |
| **JSON validity** | Share of outputs that parse | ≥ 0.98 |
| **Clean false-positive rate** | Findings per clean payslip | ≤ 0.20 |
| **Numeric-field F1** | Micro-F1 over basic, DA, gross, net, overtime hours; numeric match allows ₹1. UAN/bank are redacted and not scored. | ≥ 0.80 |
| **Out-of-generator gap** | In-generator F1 − out-of-generator F1 | ≤ 0.20 |

---

## 3. Baselines

1. **Base model** — same prompt, same decoding.
2. **Base + chain-of-thought** — "show the math before the JSON."
3. **Base + Python calculator** — the strongest baseline; the model extracts, the calculator computes.
4. **Rule engine** — deterministic upper bound on arithmetic.

If the base + calculator already reaches **F1 ≥ 0.75**, the fine-tune is decorative on arithmetic. In that case, evaluate the model on **field extraction** and **error localization** separately; that is the model's irreducible job.

---

## 4. Smoke test (before spending credits)

- 50 payslips: 25 error, 25 clean.
- Run the base model, the base+calculator, and the rule engine.
- Record finding F1, field-extraction F1, JSON validity, false positives.
- **Proceed** if base extraction F1 < 0.70 or base finding F1 < 0.50.
- **Narrow** if arithmetic is easy but extraction is hard: keep the model as an extractor.
- **Pivot** only if both are strong (F1 ≥ 0.75); with 6 days, narrow to 3 error types rather than starting a new idea.

---

## 5. Reporting table

```text
| System                  | Finding F1 | Extraction F1 | Rupee MAE | Exact total | JSON valid | Clean FP |
|-------------------------|-----------:|--------------:|----------:|------------:|-----------:|---------:|
| Rule engine             |            |               |           |             |            |          |
| Base model              |            |               |           |             |            |          |
| Base + calculator       |            |               |           |             |            |          |
| Tuned (in-generator)    |            |               |           |             |            |          |
| Tuned (out-of-generator)|            |               |           |             |            |          |
| Tuned (Hindi)           |            |               |           |             |            |          |
```

**Always report the out-of-generator row.** A model that only works on the simulator is a demo, not a release.

---

## 6. Error analysis

After each run, bucket the misses:

- Which error types are never detected?
- Which are over-detected (false positives)?
- Which layouts fail?
- Which numbers are off by a rounding rule?
- Which Hindi rows fail?

Add 100–300 rows for the top two weak buckets; do not add random rows.

---

## 7. Acceptance for submission

- Tuned beats base on **finding F1** or **field-extraction F1**.
- Out-of-generator gap is reported and ≤ 0.20 (or explained).
- Clean false-positive rate ≤ 0.20.
- JSON validity ≥ 0.98.
- The eval table is in the model card and the idea description.

---

## 8. Local tuned-adapter eval (MLX)

The trained adapter is a PEFT LoRA checkpoint on Qwen3.5-4B. The local eval
loads the 4-bit MLX base, attaches the adapter as MLX LoRA, generates one JSON
object per row, and runs the same deterministic audit as the product.

```bash
source .venv/bin/activate
pip install "mlx-lm>=0.32"

# Start with the out-of-generator split; it is the honest one.
python scripts/eval_tuned_mlx.py \
  --data data/test_out.jsonl \
  --max-tokens 1100 \
  --out artifacts/tuned_eval_out.json

# Then the in-generator and clean controls.
python scripts/eval_tuned_mlx.py \
  --data data/test_in.jsonl data/clean_control.jsonl \
  --limit 80 \
  --max-tokens 1100 \
  --out artifacts/tuned_eval_in_clean.json
```

**Why 1100 tokens:** gold completions run to 980 tokens. A lower cap truncates
the JSON and makes every row invalid, which is the most likely explanation for
the platform's `best_win_rate=0.0`. The platform serving cap is not exposed.

**Protocol:** greedy decoding (`temp=0`), `enable_thinking=False`, no system
message, one user message containing the original prompt. The adapter was
trained on `togethercomputer/Qwen3.5-4B`; the public `Qwen/Qwen3.5-4B` MLX
build is the closest ungated base. Report this as an approximation.
