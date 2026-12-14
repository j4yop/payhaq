# Kaggle release

The Hugging Face model is already public:
**https://huggingface.co/j4yop/payhaq-audit-4b**

Kaggle is the one remaining release field because it needs Kaggle API
credentials. The release is fully staged; upload is one command.

## What is staged

`python scripts/publish_kaggle.py` builds `artifacts/kaggle-payhaq/`:

```text
dataset-metadata.json
README.md
train.jsonl
dev.jsonl
test_in.jsonl
test_out.jsonl
clean_control.jsonl
adapter/                 # Qwen3.5-4B PEFT LoRA, tokenizer, config
MODEL_CARD.md
DATA_CARD.md
GO_NO_GO.md
eval_tuned_mlx.py
training_run.json
```

The dataset is ~199 MB. License: data CC-BY-4.0, adapter Apache-2.0 (inherits
the Qwen base), code MIT.

## Add credentials

Put these in `~/payhaq/.env` (never commit it):

```bash
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_api_key
```

Create the key at **https://www.kaggle.com/settings/account → Create New Token**.
Alternatively place `kaggle.json` at `~/.kaggle/kaggle.json`.

## Publish

```bash
cd ~/payhaq
source .venv/bin/activate
python scripts/publish_kaggle.py --execute
```

Expected URL:

**https://www.kaggle.com/datasets/j4yop/payhaq-karnataka-payslip-audit**

If the dataset already exists, the script retries as a new version.

## Verify

- Open the URL logged out.
- Check `README.md`, `adapter/`, and the five JSONL files are present.
- Add the URL to `docs/SUBMISSION_DRAFT.md` and the HackCulture form.

## Why this is the only gap

The challenge asks for both a Hugging Face and a Kaggle release. Hugging Face,
GitHub, the browser demo, and the video are public. Kaggle cannot be created
without the account credentials above; the upload itself is automated.
