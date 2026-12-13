"""Re-score a tuned eval run after a rule-engine fix.

The model generations are cached in the raw JSONL; only the audit changes.
This script re-parses each generation, reruns `audit_payslip`, and writes a
new raw file plus the aggregate metrics.

    python scripts/rescore_tuned_eval.py \
        artifacts/tuned_eval_raw_test_out.jsonl data/test_out.jsonl \
        artifacts/tuned_eval_rescored_test_out.jsonl
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from payhaq.eval.metrics import exact_total, field_f1, finding_f1, rupee_mae
from payhaq.rules.audit import audit_payslip
from payhaq.schema import Payslip

FIELDS = ["basic", "da", "gross", "net", "overtime_hours"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()

    gold = {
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

    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    parsed_rows: list = []
    gold_rows: list[dict] = []
    clean_rows = clean_fp = valid = pay_date_ok = 0
    rescored = []

    for row in raw_rows:
        source = gold[row["id"]]
        expected = source["meta"]["gold_audit"]
        true_types.extend(f["error_type"] for f in expected["findings"])
        true_totals.append(float(expected["total_underpayment"]))
        if expected.get("clean"):
            clean_rows += 1
        extracted = None
        try:
            text = row["raw"]
            data = json.loads(text[text.find("{") :])
            extracted = Payslip.from_dict(data)
            valid += 1
            if extracted.pay_date == str(source["payslip"].get("pay_date", "")):
                pay_date_ok += 1
            audit = audit_payslip(extracted)
            pred_types.extend(f.error_type for f in audit.findings)
            pred_totals.append(audit.total_underpayment)
            if expected.get("clean") and not audit.clean:
                clean_fp += 1
            row["audit"] = audit.to_dict()
            row["valid"] = True
            row["error"] = None
        except (ValueError, KeyError, TypeError) as exc:
            row["audit"] = None
            row["valid"] = False
            row["error"] = f"{type(exc).__name__}: {exc}"
            pred_totals.append(0.0)
        parsed_rows.append(extracted)
        gold_rows.append(source["payslip"])
        rescored.append(row)

    args.out.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rescored) + "\n",
        encoding="utf-8",
    )
    report = {
        "rows": len(raw_rows),
        "json_valid_rate": valid / len(raw_rows) if raw_rows else 0.0,
        "pay_date_accuracy": pay_date_ok / len(raw_rows) if raw_rows else 0.0,
        "field_f1": field_f1(parsed_rows, gold_rows, FIELDS),
        "finding_f1": finding_f1(pred_types, true_types),
        "rupee_mae": rupee_mae(pred_totals, true_totals),
        "exact_total": exact_total(pred_totals, true_totals),
        "clean_false_positive_rate": (clean_fp / clean_rows) if clean_rows else 0.0,
    }
    print(json.dumps(report, indent=2))
    args.out.with_name(args.out.stem + "_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
