"""Check that dataset splits do not share prompts (leakage guard)."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def prompt_hashes(path: Path) -> set[str]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {hashlib.sha256(row["prompt"].encode("utf-8")).hexdigest() for row in rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()

    sets = {path: prompt_hashes(path) for path in args.paths}
    overlaps = 0
    paths = list(sets)
    for i, left in enumerate(paths):
        for right in paths[i + 1 :]:
            overlap = len(sets[left] & sets[right])
            overlaps += overlap
            print(f"{left} ∩ {right}: {overlap}")
    if overlaps:
        raise SystemExit(f"FAIL: {overlaps} overlapping prompt(s) across splits")
    print("OK: no prompt overlap across splits")


if __name__ == "__main__":
    main()
