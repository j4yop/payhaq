"""Stage a Hugging Face model repo for the PayHaq LoRA adapter.

The upload itself needs ``HF_TOKEN``; this script has no credentials and can
run now. It copies the adapter and the reproducible evaluation assets into
``artifacts/hf-model`` with a valid model-card frontmatter.

    python scripts/stage_hf_model.py
    # then, once HF_TOKEN is set:
    python scripts/publish_hf.py --repo-id j4yop/payhaq-audit-4b \
        --adapter-dir artifacts/hf-model --execute
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "artifacts" / "best-checkpoint"
OUT = ROOT / "artifacts" / "hf-model"

FRONTMATTER = """---
base_model: Qwen/Qwen3.5-4B
library_name: peft
license: apache-2.0
language:
  - en
  - hi
tags:
  - payslip
  - payroll
  - india
  - karnataka
  - lora
  - sft
  - qwen3.5
---

"""


def main() -> None:
    if not ADAPTER.exists():
        raise SystemExit(f"adapter not found: {ADAPTER}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # The adapter weights and tokenizer are the artifact; the stock PEFT
    # README is replaced by the project model card below.
    for path in ADAPTER.iterdir():
        if path.name == "README.md":
            continue
        if path.is_file():
            shutil.copy2(path, OUT / path.name)

    model_card = (ROOT / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8")
    (OUT / "README.md").write_text(FRONTMATTER + model_card, encoding="utf-8")
    shutil.copy2(ROOT / "docs" / "DATA_CARD.md", OUT / "DATA_CARD.md")
    shutil.copy2(ROOT / "docs" / "GO_NO_GO.md", OUT / "GO_NO_GO.md")
    shutil.copy2(ROOT / "scripts" / "eval_tuned_mlx.py", OUT / "eval_tuned_mlx.py")

    run = {
        "run_id": "f21521c0-38b7-4ef2-bc94-e98b316726de",
        "dataset_id": "148b5747-96cf-4fbc-9824-4b17c85080c9",
        "base_model": "togethercomputer/Qwen3.5-4B",
        "public_base": "Qwen/Qwen3.5-4B",
        "method": "SFT (instruction), LoRA",
        "iterations": 3,
        "epochs": 4,
        "eval_loss": 0.01341120433062315,
        "global_step": 92,
        "platform_best_win_rate": 0.0,
        "note": "Platform win rate is not used as evidence; see the model card.",
    }
    (OUT / "training_run.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    (OUT / "requirements-eval.txt").write_text("mlx-lm>=0.32\n", encoding="utf-8")

    print(f"staged {OUT}")
    for path in sorted(OUT.iterdir()):
        print(f"  {path.name} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
