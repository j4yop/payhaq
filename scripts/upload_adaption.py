"""Upload the PayHaq extraction JSONL to Adaption as a raw dataset.

The file must have `prompt` and `completion` columns. The completion is the
structured Payslip JSON, not the audit.

Dry run by default. Pass --execute after setting ADAPTION_API_KEY.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, default=Path("data/train.jsonl"))
    parser.add_argument("--prompt-col", default="prompt")
    parser.add_argument("--completion-col", default="completion")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    if not args.path.exists():
        raise SystemExit(f"dataset not found: {args.path}")
    print(f"Dataset: {args.path} ({args.path.stat().st_size / 1e6:.1f} MB)")
    print(f"Mapping: prompt={args.prompt_col!r}, completion={args.completion_col!r}")
    print("Mode: raw (skips Adaptive Data; trains on prompt/completion as-is)")

    if not args.execute:
        print("\nDry run. Add --execute after setting ADAPTION_API_KEY.")
        return

    if not os.environ.get("ADAPTION_API_KEY"):
        raise SystemExit("Set ADAPTION_API_KEY in the environment or .env first.")

    from adaption import Adaption

    client = Adaption()
    dataset = client.datasets.upload_file(
        str(args.path),
        processing_mode="raw",
        column_mapping={
            "prompt": args.prompt_col,
            "completion": args.completion_col,
        },
    )
    dataset_id = getattr(dataset, "dataset_id", None) or dataset.id
    print(f"Uploaded: {dataset_id} (status: {getattr(dataset, 'status', 'unknown')})")
    dataset = client.datasets.wait_for_completion(dataset_id)
    print(f"Ready: {dataset_id} (status: {dataset.status})")
    print("\nNext: price the AutoScientist run in the Adaption app, then launch it.")


if __name__ == "__main__":
    main()
