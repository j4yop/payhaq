"""Stage and publish the PayHaq release on Kaggle.

The Hugging Face model is already public. This script builds a Kaggle-ready
dataset containing the synthetic payslips, the LoRA adapter, the model card,
the data card, the eval harness, and the training metadata.

Dry run by default. With `--execute` it calls the Kaggle CLI, which needs a
Kaggle API token in `KAGGLE_API_TOKEN` or `~/.kaggle/access_token`.

    python scripts/publish_kaggle.py
    python scripts/publish_kaggle.py --execute
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "kaggle-payhaq"
DATA = ROOT / "data"
ADAPTER = ROOT / "artifacts" / "best-checkpoint"

DATASET_METADATA = {
    "title": "PayHaq — Karnataka payslip audit dataset",
    "id": "j4yop/payhaq-karnataka-payslip-audit",
    "licenses": [{"name": "CC-BY-4.0"}],
    "description": (
        "Synthetic Karnataka payslips with exact payroll-error labels, plus the "
        "Qwen3.5-4B LoRA adapter and local evaluation harness from PayHaq. "
        "Covers PF, ESI, professional tax, overtime, unauthorised deductions, and "
        "Form V. Code: https://github.com/j4yop/payhaq. Model: "
        "https://huggingface.co/j4yop/payhaq-audit-4b. The data is synthetic; "
        "no real employees or payslips."
    ),
    "isPrivate": False,
}

README = """# PayHaq — Karnataka payslip audit dataset + Qwen3.5-4B LoRA

PayHaq is an India-first payslip auditor. This Kaggle dataset contains the
synthetic Karnataka payslips used to train the extraction adapter, the released
adapter itself, and the evaluation harness.

## Contents

- `train.jsonl`, `dev.jsonl`, `test_in.jsonl`, `test_out.jsonl`, `clean_control.jsonl`
- `adapter_model.safetensors`, `adapter_config.json`, tokenizer files — PEFT LoRA
  adapter for Qwen3.5-4B (Apache-2.0 base license)
- `MODEL_CARD.md`, `DATA_CARD.md`, `GO_NO_GO.md`
- `eval_tuned_mlx.py` — local Apple Silicon evaluation
- `training_run.json` — run and dataset IDs, hyperparameters, loss

## Results

On the 30-row adversarial out-of-generator set:

| Metric | Tuned Qwen3.5-4B |
|---|---:|
| Valid JSON | 1.00 |
| Numeric-field F1 | 0.988 |
| Finding F1 | 0.952 |
| Rupee MAE | ₹3.56 |
| Exact total | 0.933 |
| Clean false-positive rate | 0.00 |

The 4B proxy baseline was at finding F1 0.00 and clean FP 1.00.

## Links

- Code: https://github.com/j4yop/payhaq
- Model: https://huggingface.co/j4yop/payhaq-audit-4b
- Permanent demo: https://payhaq-web.vercel.app/app.html

## Disclaimer

Synthetic data only. This is an audit assistant, not legal or tax advice.
"""


def build() -> None:
    DATASET_METADATA["id"] = (
        f"{resolve_username(required=False) or 'j4yop'}/payhaq-karnataka-payslip-audit"
    )
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for name in ("train.jsonl", "dev.jsonl", "test_in.jsonl", "test_out.jsonl", "clean_control.jsonl"):
        source = DATA / name
        if not source.exists():
            raise SystemExit(f"missing data/{name}; run the dataset generation first")
        shutil.copy2(source, OUT / name)

    if not ADAPTER.exists():
        raise SystemExit(f"missing adapter: {ADAPTER}")
    for path in ADAPTER.iterdir():
        if path.is_file() and path.name != "README.md":
            shutil.copy2(path, OUT / path.name)

    for name in ("MODEL_CARD.md", "DATA_CARD.md", "GO_NO_GO.md"):
        shutil.copy2(ROOT / "docs" / name, OUT / name)
    shutil.copy2(ROOT / "scripts" / "eval_tuned_mlx.py", OUT / "eval_tuned_mlx.py")

    run = {
        "run_id": "f21521c0-38b7-4ef2-bc94-e98b316726de",
        "dataset_id": "148b5747-96cf-4fbc-9824-4b17c85080c9",
        "base_model": "Qwen/Qwen3.5-4B",
        "method": "SFT (instruction), LoRA",
        "iterations": 3,
        "epochs": 4,
        "eval_loss": 0.01341120433062315,
        "adapter": "PEFT LoRA r32 / alpha 64",
        "public_model": "https://huggingface.co/j4yop/payhaq-audit-4b",
    }
    (OUT / "training_run.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    (OUT / "dataset-metadata.json").write_text(
        json.dumps(DATASET_METADATA, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "README.md").write_text(README, encoding="utf-8")
    print(f"staged {OUT}")
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"  {total / 1048576:.1f} MB")


def load_kaggle_env() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if line.startswith(("KAGGLE_USERNAME=", "KAGGLE_KEY=")):
            key, value = line.split("=", 1)
            value = value.strip()
            if value:
                os.environ.setdefault(key.strip(), value)


def resolve_username(required: bool = True) -> str:
    """Read the Kaggle username from the env or ~/.kaggle/kaggle.json."""
    load_kaggle_env()
    username = os.environ.get("KAGGLE_USERNAME", "").strip()
    if not username:
        config = Path.home() / ".kaggle" / "kaggle.json"
        if config.exists():
            try:
                username = str(json.loads(config.read_text()).get("username", "")).strip()
            except (json.JSONDecodeError, OSError):
                username = ""
    if not username and required:
        raise SystemExit(
            "No Kaggle username. Add KAGGLE_USERNAME/KAGGLE_KEY to .env "
            "or put kaggle.json in ~/.kaggle/."
        )
    return username


def publish() -> None:
    resolve_username()
    kaggle = shutil.which("kaggle") or "/opt/anaconda3/bin/kaggle"
    if not Path(kaggle).exists():
        raise SystemExit("kaggle CLI not found; pip install kaggle and add credentials")
    build()
    print("Uploading a new Kaggle dataset …")
    result = subprocess.run(
        [kaggle, "datasets", "create", "-p", str(OUT)],
        text=True,
        check=False,
    )
    if result.returncode != 0:
        print("Create failed; trying a new version (the dataset may already exist) …")
        subprocess.run(
            [
                kaggle,
                "datasets",
                "version",
                "-p",
                str(OUT),
                "-m",
                "PayHaq v0.1.0 — adapter, data, cards, eval",
            ],
            check=True,
        )
    print(f"https://www.kaggle.com/datasets/{DATASET_METADATA['id']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    build()
    if args.execute:
        publish()
    else:
        print("Dry run. Add --execute to upload; needs a Kaggle API token.")


if __name__ == "__main__":
    main()
