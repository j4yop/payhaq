"""Publish the PayHaq LoRA adapter to Hugging Face.

Dry run by default. Pass --execute after `huggingface-cli login` or
`HF_TOKEN` is set.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-id", required=True, help="e.g. j4yop/payhaq-audit-4b")
    parser.add_argument("--adapter-dir", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    print(f"Repo:    {args.repo_id}")
    print(f"Adapter: {args.adapter_dir}")
    if not args.adapter_dir.exists():
        raise SystemExit(f"Adapter directory not found: {args.adapter_dir}")

    if not args.execute:
        print("\nDry run. Add --execute after logging in to Hugging Face.")
        return

    if not os.environ.get("HF_TOKEN"):
        raise SystemExit("Set HF_TOKEN or run `huggingface-cli login` first.")

    from huggingface_hub import HfApi

    api = HfApi()
    api.create_repo(repo_id=args.repo_id, repo_type="model", exist_ok=True)
    api.upload_folder(
        repo_id=args.repo_id,
        folder_path=str(args.adapter_dir),
        repo_type="model",
        commit_message="PayHaq Audit 4B v0.1.0",
    )
    print(f"Uploaded to https://huggingface.co/{args.repo_id}")


if __name__ == "__main__":
    main()
