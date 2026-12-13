# Deploy the PayHaq Demo to Hugging Face Spaces

**Permanent browser demo (Vercel/Pyodide):** https://payhaq-live.vercel.app/app.html
**Full Gradio demo (temporary share):** https://47dd965d32b4f8b8f2.gradio.live
The Space is the permanent release link.

The Space is a **Gradio demo of the rule-engine baseline**. The fine-tuned
Qwen3.5-4B checkpoint is evaluated separately; a 4B model needs a GPU Space or
a hosted inference endpoint, so the free CPU Space keeps the deterministic
extractor.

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

## 5. Tuned model in the demo

The local and public demos expose **Rules (fast)** and **Tuned Qwen3.5-4B (slow)**; the tuned option works end-to-end in the UI. The public Gradio share runs on this Mac, so it has the model; a free CPU Space would not.
The tuned option loads the 4-bit MLX base plus the PEFT adapter lazily and takes
~30 s per payslip on an M3. The public free CPU Space does **not** bundle the
3 GB model, so it shows only the rules option and stays fast.

The tuned model beats the proxy on the adversarial set (finding F1 0.952,
MAE ₹3.56, clean FP 0.00), so the local toggle is enabled. A GPU
Space or hosted endpoint would be needed to expose it publicly; do not add the
3 GB weights to the free CPU Space.

## Notes

- Do not upload real payslips or keys.
- The Space uses synthetic samples only.
- The demo says “audit, not legal advice.”
- HF Spaces free CPU is enough for the rule engine; a 4B model needs a GPU
  Space or a hosted inference endpoint.
