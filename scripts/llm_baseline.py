"""Run a local Ollama model on a PayHaq JSONL split.

Usage:
    python scripts/llm_baseline.py data/test_in.jsonl --model qwen2.5:0.5b --limit 5
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from payhaq.baseline.llm import evaluate_llm


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--model", default="qwen2.5:0.5b")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    records = [
        json.loads(line)
        for line in args.path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    report = evaluate_llm(records, args.model, limit=args.limit)
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"wrote {args.report}")


if __name__ == "__main__":
    main()
