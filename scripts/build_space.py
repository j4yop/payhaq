"""Build a self-contained Hugging Face Space bundle in artifacts/space.

The bundle contains the demo app, the package, and the sample payslips, so
it can be uploaded as a Gradio Space without path surprises.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "space"

APP = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from payhaq.demo.app import main

if __name__ == "__main__":
    main()
'''

README = '''---
title: PayHaq
emoji: 💸
colorFrom: indigo
colorTo: yellow
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
---

# PayHaq

**Your payslip owes you.** An India-first payslip auditor for PF, ESI,
professional tax, overtime, and Form V, with tax-break leads. This demo uses
the deterministic rule engine; the fine-tuned Qwen3.5-4B adapter is released
separately because a 4B model needs a GPU Space.

Use synthetic samples only. This is an audit, not legal advice.
'''


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo")
    shutil.copytree(ROOT / "src" / "payhaq", OUT / "src" / "payhaq", ignore=ignore)
    shutil.copytree(ROOT / "samples", OUT / "samples", ignore=ignore)
    (OUT / "app.py").write_text(APP, encoding="utf-8")
    (OUT / "requirements.txt").write_text("gradio>=4\n", encoding="utf-8")
    (OUT / "README.md").write_text(README, encoding="utf-8")
    print(f"built {OUT}")
    print("contents:")
    for path in sorted(OUT.rglob("*")):
        if path.is_file():
            print(" ", path.relative_to(OUT))


if __name__ == "__main__":
    main()
