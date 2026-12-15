# Kaggle release

**Public dataset:** https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit

Published 15 Dec 2026. Public, searchable logged out. It contains:

- `adapter_model.safetensors`, `adapter_config.json`, tokenizer and processor files
  (Qwen3.5-4B PEFT LoRA)
- `train.jsonl`, `dev.jsonl`, `test_in.jsonl`, `test_out.jsonl`,
  `clean_control.jsonl`
- `MODEL_CARD.md`, `DATA_CARD.md`, `GO_NO_GO.md`, `README.md`
- `eval_tuned_mlx.py`, `training_run.json`, `trainer_state.json`

License: data CC-BY-4.0; adapter Apache-2.0 (inherits the Qwen base); code MIT.

## Reproduce the upload

`python scripts/publish_kaggle.py` builds `artifacts/kaggle-payhaq/` (~199 MB)
with a flat layout. Authentication uses a Kaggle API token, which the current
CLI stores at `~/.kaggle/access_token` (mode 600) or in `KAGGLE_API_TOKEN`.
Do not use the legacy `kaggle.json` flow; Kaggle now issues `KGAT_…` access
tokens.

```bash
cd ~/payhaq
source .venv/bin/activate
python scripts/publish_kaggle.py --execute
```

The script reads `KAGGLE_USERNAME` from `.env` (or from the token), builds the
dataset, and creates it. Two CLI behaviors matter:

- `create` defaults to **private**; pass `-u` / `--public` to publish.
- `create` **skips directories**; the staging script flattens the adapter and
  data into the dataset root so every file uploads.

If the dataset already exists, create a new version instead:

```bash
kaggle datasets version -p artifacts/kaggle-payhaq -m "PayHaq v0.1.0"
```

## Verify

- Open the URL in a private window.
- Confirm all five JSONL files and `adapter_model.safetensors` are present.
- Confirm the dataset appears in `kaggle datasets list -s PayHaq` without `-m`
  (public datasets are searchable; private ones are not).
- `kaggle datasets status j4yeeh/payhaq-karnataka-payslip-audit` should print
  `ready`.

## Links

- Code: https://github.com/j4yop/payhaq
- Model: https://huggingface.co/j4yop/payhaq-audit-4b
- Permanent demo: https://payhaq-web.vercel.app/app.html
