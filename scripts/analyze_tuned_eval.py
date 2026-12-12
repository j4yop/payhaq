"""Per-error-type analysis for a tuned MLX eval run.

    python scripts/analyze_tuned_eval.py \
        artifacts/tuned_eval_raw_test_out.jsonl data/test_out.jsonl

The aggregate metrics are in the eval report; this script answers the next
question: which error types are missed, and which are over-predicted?
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path, help="Raw JSONL written by eval_tuned_mlx.py")
    parser.add_argument("data", type=Path, help="The matching split JSONL")
    args = parser.parse_args()

    gold_by_id = {
        row["id"]: row
        for row in (
            json.loads(line)
            for line in args.data.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    raw_rows = [
        json.loads(line)
        for line in args.raw.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    gold = Counter()
    predicted = Counter()
    true_positive = Counter()
    invalid = []
    for row in raw_rows:
        source = gold_by_id.get(row.get("id"), {})
        gold_types = [f["error_type"] for f in source.get("meta", {}).get("gold_audit", {}).get("findings", [])]
        pred_types = [f["error_type"] for f in (row.get("audit") or {}).get("findings", [])]
        gold.update(gold_types)
        predicted.update(pred_types)
        true_positive.update(set(gold_types) & set(pred_types))
        if not row.get("valid"):
            invalid.append((row.get("id"), row.get("error")))

    print(f"rows: {len(raw_rows)}  valid: {len(raw_rows) - len(invalid)}  invalid: {len(invalid)}")
    print(f"{'error_type':30s} {'gold':>5s} {'pred':>5s} {'tp':>5s} {'recall':>7s} {'precision':>9s}")
    for error_type in sorted(set(gold) | set(predicted)):
        g = gold[error_type]
        p = predicted[error_type]
        tp = true_positive[error_type]
        recall = tp / g if g else 0.0
        precision = tp / p if p else 0.0
        print(f"{error_type:30s} {g:5d} {p:5d} {tp:5d} {recall:7.2f} {precision:9.2f}")
    if invalid:
        print("\ninvalid rows:")
        for row_id, error in invalid[:10]:
            print(f"  {row_id}: {error}")


if __name__ == "__main__":
    main()
