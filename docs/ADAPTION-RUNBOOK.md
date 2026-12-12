# Adaption Runbook — Stage 3 Gate + Stage 4 Training

**Goal:** pass the 4B base + calculator smoke test, upload the PayHaq extraction set, launch a 2-iteration Qwen3.5-4B LoRA SFT run, and evaluate the checkpoint.

**Budget:** 1,250 credits. Target training spend ≤ 600; hard stop at 900.
**Deadline:** submit by **16 December 2026**, 11:59 PM IST.

---

## 0. Prerequisites

- Repo at `~/payhaq`, branch `main`.
- Python 3.12+ and the venv active.
- The Adaption API key from the app.
- 1,000 + 250 credits in the workspace.
- The generated splits in `data/`:

```bash
cd ~/payhaq
source .venv/bin/activate
ls -lh data/train.jsonl data/test_in.jsonl data/test_out.jsonl data/clean_control.jsonl
```

If the files are missing:

```bash
python scripts/generate_dataset.py --rows 1400 --out data/train_standard.jsonl --template standard --seed 42 --id-prefix std --split-name train_std
python scripts/generate_dataset.py --rows 300 --out data/train_independent.jsonl --template independent --seed 43 --id-prefix ind --split-name train_ind
python scripts/generate_dataset.py --rows 300 --out data/train_noisy.jsonl --template noisy --noisy-variant train --seed 44 --id-prefix noisy --split-name train_noisy
cat data/train_standard.jsonl data/train_independent.jsonl data/train_noisy.jsonl > data/train.jsonl
python scripts/generate_dataset.py --rows 250 --out data/dev.jsonl --template standard --seed 7 --id-prefix dev --split-name dev
python scripts/generate_dataset.py --rows 250 --out data/test_in.jsonl --template standard --seed 11 --id-prefix testin --split-name testin
python scripts/generate_dataset.py --rows 30 --out data/test_out.jsonl --template adversarial --seed 13 --id-prefix testout --split-name testout
python scripts/generate_dataset.py --rows 200 --out data/clean_control.jsonl --template standard --seed 17 --clean-rate 1.0 --id-prefix clean --split-name clean
python scripts/check_splits.py data/train.jsonl data/dev.jsonl data/test_in.jsonl data/clean_control.jsonl data/test_out.jsonl
```

Expected: `OK: no prompt overlap across splits`.

---

## 1. Set the Adaption key safely

1. Open **https://adaptionlabs.ai/app/settings?tab=api_keys**.
2. Create a key and copy it once.
3. In the repo:

```bash
cd ~/payhaq
cp .env.example .env       # skip if .env exists
# edit .env and set:
# ADAPTION_API_KEY=pt_live_...
set -a
source .env
set +a
python -c "import os; print('key set:', bool(os.environ.get('ADAPTION_API_KEY')))"
```

Expected: `key set: True`.

**Never commit `.env`.** It is gitignored. Do not paste the key into a shell history you share, a GitHub issue, or a chat.

Install the SDK and training extra:

```bash
pip install -e ".[train]"
python -c "import adaption; print(adaption.__version__ if hasattr(adaption, '__version__') else 'adaption installed')"
```

---

## 2. Confirm credits

Open **https://adaptionlabs.ai/app** and check the workspace balance. It should show **1,250 credits** (1,000 + 250).

- If it shows 0 or the wrong workspace, stop and contact `support@hackculture.in` before uploading anything.
- The API key must belong to the same workspace as the credits.
- Do not spend credits on a test run until the balance is confirmed.

---

## 3. Run the 4B base + calculator smoke test

This is the Stage 3 gate. The model extracts the Payslip; the rule engine audits it.

### 3A. Local Ollama (recommended if you do not have a hosted 4B key)

Check the server:

```bash
ollama list
```

If the server is not running:

```bash
nohup ollama serve > /tmp/payhaq-ollama.log 2>&1 &
```

Pull the closest available 4B model:

```bash
nohup ollama pull qwen3:4b > /tmp/payhaq-qwen4b.log 2>&1 &
```

- If `qwen3:4b` is unavailable, use `qwen2.5:3b` as a proxy. It is not the exact Qwen3.5-4B; note that in the report.
- Download may take 20–40 minutes at ~1.3 MB/s. Check `/tmp/payhaq-qwen4b.log`.

Run 5 clean + 5 adversarial:

```bash
python scripts/llm_baseline.py data/test_in.jsonl --model qwen3:4b --limit 5 --report data/base_in.json
python scripts/llm_baseline.py data/test_out.jsonl --model qwen3:4b --limit 5 --report data/base_out.json
```

Expected output fields:

```json
{
  "model": "qwen3:4b",
  "rows": 5,
  "json_valid_rate": 0.8,
  "payslip_shape_rate": 0.8,
  "field_f1": 0.7,
  "finding_f1": 0.4,
  "rupee_mae": 500.0,
  "exact_total": 0.4,
  "clean_false_positive_rate": 0.0
}
```

**Gate:**

- **Proceed** if `field_f1 < 0.70` or `finding_f1 < 0.50` on the adversarial split. The model has room.
- **Narrow** if `field_f1 ≥ 0.70` and `finding_f1 ≥ 0.50`: the base+calculator is strong. Keep the model as an extractor, evaluate extraction separately, or reduce to three error types.
- **Do not** use the local 0.5B as the gate; it failed JSON entirely. The 4B proxy is the minimum.

### 3B. Hosted OpenAI-compatible (optional)

If you have an OpenRouter/Fireworks/Together key with a 4B model, use the same prompt and JSON mode. The current harness is Ollama-only; either extend `scripts/llm_baseline.py` with a `--base-url` backend or run the local route above. The exact base model on Adaption is Qwen3.5-4B; a hosted 4B is a closer proxy than a 3B.

---

## 4. Upload the raw dataset to Adaption

Raw mode skips Adaptive Data and trains on the `prompt`/`completion` columns as-is. The completion is the **structured Payslip JSON**, not the audit.

```bash
python scripts/upload_adaption.py --path data/train.jsonl --execute
```

Expected:

```text
Dataset: data/train.jsonl (xx.x MB)
Mapping: prompt='prompt', completion='completion'
Mode: raw (skips Adaptive Data; trains on prompt/completion as-is)
Uploaded: dataset_... (status: pending)
Ready: dataset_... (status: succeeded)
```

If it fails:

- `401/403`: key wrong/expired or wrong workspace.
- `column_mapping`: the JSONL must have `prompt` and `completion` keys.
- `too large`: check the file size and the plan limit.
- `completion` must be a string; do not upload the audit in `meta`.

**Do not call `datasets.adapt` for this dataset.** Raw mode is ready for AutoScientist.

---

## 5. Price the run in the app

The SDK `autoscientist.create` does not document an estimate flag. Use the app's order summary for the first run.

1. Open **https://adaptionlabs.ai/app** → **AutoScientist**.
2. Select the uploaded dataset.
3. Choose:
   - Model: **Qwen/Qwen3.5-4B** (or Gemma 3 4B).
   - Training method: **SFT / instruction**.
   - Iterations: **2**.
   - Target win rate: **0.70**.
   - LoRA: default rank.
   - Domain/diversity expansion: **off** unless the data is clearly narrow.
4. Read **Confirm your optimization choices** → order summary.
5. Confirm the training cost is **≤ 600 credits** and the total (including any expansion) is **≤ 900**.

If the estimate is too high:

- Reduce rows to 1,500.
- Use **1 iteration**.
- Disable expansion.
- Use Gemma 3 4B if it is cheaper for your workspace.

Do not confirm if the estimate exceeds 900. You need a buffer for a second run or an eval.

---

## 6. Launch the run

### Option A — app (recommended for the first run)

Confirm the order in the app. The app will show the run ID and the training progress.

### Option B — SDK

```bash
python scripts/train_autoscientist.py \
  --dataset-id dataset_xxx \
  --model Qwen/Qwen3.5-4B \
  --iterations 2 \
  --target-win-rate 0.70 \
  --execute \
  --wait
```

Expected:

```text
AutoScientist request:
{...}
Launched run autoscientist_run_... (status: pending)
Finished: status=succeeded iterations=2/2 best_win_rate=0.7... download_available=True
```

- `wait_for_completion` has a 4-hour default timeout. If it times out, call it again with the same run ID; training continues.
- Do not launch a second run while the first is running.
- Do not use DPO. It needs 12,000 preference pairs and will consume the budget.

---

## 7. Monitor and interpret

Check the run:

```python
from adaption import Adaption
client = Adaption()
run = client.autoscientist.get("autoscientist_run_...")
print(run.status, run.iterations_completed, run.max_iterations)
print(run.best_win_rate, run.download_available)
```

- **`best_win_rate`** is the base-vs-adapted win rate on dataset-derived evaluations. 0.70 means the adapted model won roughly 70% of head-to-head comparisons.
- **`succeeded`** means the target was reached **or** the iterations were exhausted. Compare `best_win_rate` to 0.70; do not assume success = target.
- **Flat/negative win rate:** add 100–300 rows for the weak error types, use a larger model, or try more epochs. Do not add random rows.
- **Overfitting:** training loss falls, eval loss rises; stop and use the earlier checkpoint.
- **Failed:** read `run.error`; common causes are wrong model ID, too few rows (SFT min 1,000), or credit exhaustion.

---

## 8. Download and evaluate

```python
from adaption import Adaption

client = Adaption()
run_id = "autoscientist_run_..."
run = client.autoscientist.get(run_id)

if run.status != "succeeded":
    raise SystemExit(f"run not complete: {run.status}")
if not run.download_available:
    raise SystemExit("checkpoint not available")

with client.autoscientist.with_streaming_response.download(run.id) as response:
    response.stream_to_file("artifacts/best-checkpoint.tgz")
print("downloaded", run.best_win_rate)
```

Extract:

```bash
mkdir -p artifacts/best-checkpoint
tar xf artifacts/best-checkpoint.tgz -C artifacts/best-checkpoint
ls artifacts/best-checkpoint
```

Expected files: `adapter_config.json`, `adapter_model.safetensors`, `tokenizer.json`, `trainer_state.json`.

**Official signal:** the platform's `best_win_rate`.

**Our own eval:** run the LoRA on `test_in`, `test_out`, and `clean_control` with the same prompt and the rule engine. Report:

- field F1
- finding F1
- rupee MAE
- exact total
- JSON validity
- clean false-positive rate
- adversarial gap

Acceptance:

- Tuned beats the base on **field F1** or **finding F1**.
- Adversarial gap is reported and ≤ 0.20, or explained.
- Clean false-positive rate ≤ 0.20.
- JSON validity ≥ 0.98.

If the tuned model does not beat the base+calculator, narrow the claim to **extraction on unseen layouts** or reduce to three error types. Do not claim a general win.

---

## 9. Publish

1. Hugging Face:

```bash
python scripts/publish_hf.py \
  --repo-id j4yop/payhaq-audit-4b \
  --adapter-dir artifacts/best-checkpoint \
  --execute
```

2. Kaggle: create a model/dataset, upload the adapter, model card, and eval table; link the HF repo.
3. Update `docs/MODEL_CARD.md` with:
   - base model and license
   - training data and split sizes
   - `best_win_rate`
   - field F1, finding F1, MAE, exact total, clean FP
   - adversarial gap
   - limitations (synthetic data, Karnataka only, not legal advice)
4. Tag GitHub `v0.1.0`.
5. Add the HF/Kaggle links to the HackCulture submission.

---

## 10. Decision gates and troubleshooting

| Gate | Pass | If not |
|---|---|---|
| 4B base + calculator | field F1 < 0.70 or finding F1 < 0.50 on adversarial | Narrow to extraction/3 error types |
| Training spend | ≤ 600 | Reduce rows/iterations, disable expansion |
| Run | `succeeded` + `download_available` | Read `error`; retry once with fewer rows |
| Tuned vs base | Tuned > base on field or finding F1 | Add weak-type rows; run 2 only if credits allow |
| Release | HF + Kaggle public, logged out | Fix links before submission |
| Deadline | Submit by 16 Dec | 17 Dec is buffer only |

**Common errors:**

- `No active API key` → `source .env` in the same shell.
- `401` → key expired or wrong workspace.
- `dataset_id not found` → upload finished in a different workspace.
- `min rows` → 2,000 rows is above the 1,000 SFT minimum; check the completion column is not empty.
- `model not found` → use `client.autoscientist.list_models()` and copy the exact ID.
- `download_available=False` → run is still running or failed; check status/error.
- `win rate flat` → add 100–300 rows for the weakest error type; do not add random rows.

**Hard rules:**

- No DPO.
- No second run while the first is running.
- No more than 900 credits total.
- No real payslips or keys in the repo.
- Submit by 16 December.
