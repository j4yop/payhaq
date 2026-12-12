# Deploy the PayHaq Demo to Hugging Face Spaces

The Space is a **Gradio demo of the rule-engine baseline**. After training, the
same UI will use the fine-tuned model for extraction.

## 1. Build the bundle

```bash
cd ~/payhaq
source .venv/bin/activate
python scripts/build_space.py
```

This creates `artifacts/space/` with:

```text
app.py
requirements.txt
README.md
src/payhaq/...
samples/*.json
```

## 2. Test the bundle locally

```bash
cd artifacts/space
python -m venv .venv-space
source .venv-space/bin/activate
pip install -r requirements.txt
python app.py
```

Open the printed URL and test the three samples + a pasted payslip.

## 3. Deploy

Set a Hugging Face token with **write** access:

```bash
export HF_TOKEN=hf_...
```

Create the Space and upload the bundle:

```python
from huggingface_hub import HfApi

api = HfApi()
repo_id = "j4yop/payhaq-demo"
api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="gradio", exist_ok=True)
api.upload_folder(
    repo_id=repo_id,
    repo_type="space",
    folder_path="artifacts/space",
    commit_message="PayHaq rule-engine demo v0.1.0",
)
print(f"https://huggingface.co/spaces/{repo_id}")
```

Or use the Space web UI: **New Space → Gradio → upload the contents of
`artifacts/space/`**.

## 4. Verify

- Open the Space logged out.
- Audit `pf_error_payslip.json`: total ₹3,816.
- Audit `clean_payslip.json`: clean, ₹0.
- Paste a standard payslip text: it parses and audits.
- Download the evidence pack.
- Switch to हिंदी: summary and letter change; rule citations stay English.

## 5. Update after training

Once the Qwen3.5-4B checkpoint is evaluated:

1. Replace the parser in `src/payhaq/demo/app.py` with the model extraction call.
2. Rebuild the bundle.
3. Re-upload with `commit_message="PayHaq v0.1.0 — tuned model"`.
4. Add the Space URL to the HackCulture submission.

## Notes

- Do not upload real payslips or keys.
- The Space uses synthetic samples only.
- The demo says “audit, not legal advice.”
- HF Spaces free CPU is enough for the rule engine; a 4B model needs a GPU
  Space or a hosted inference endpoint.
