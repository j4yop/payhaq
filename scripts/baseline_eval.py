"""Stage 3 baseline: parse the rendered payslip, audit it, compare to gold.

This is the deterministic lower bound. It reads the prompt text, never the
gold `payslip` JSON. If a regex parser already matches the gold on a layout,
the model must beat it on the harder/independent layouts.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from payhaq.baseline.parser import ParseError, parse_payslip_text
from payhaq.eval.metrics import exact_total, field_f1, finding_f1, rupee_mae
from payhaq.rules.audit import audit_payslip

FIELDS = ["basic", "da", "gross", "net", "overtime_hours"]
ALL_FIELDS = ["uan", "bank_account_masked", "basic", "da", "gross", "net", "overtime_hours"]


def field_accuracy(parsed, gold: dict) -> float:
    matches = 0
    for field in FIELDS:
        parsed_value = float(getattr(parsed, field, 0.0))
        gold_value = float(gold.get(field, 0.0))
        if abs(parsed_value - gold_value) <= 1.0:
            matches += 1
    return matches / len(FIELDS)


def evaluate(path: Path) -> dict:
    records = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    parse_ok = 0
    field_scores: list[float] = []
    parsed_rows: list = []
    gold_rows: list[dict] = []
    clean_rows = 0
    clean_false_positives = 0

    for row in records:
        gold_audit = row["meta"]["gold_audit"]
        gold_payslip = row["payslip"]
        true_types.extend(f["error_type"] for f in gold_audit["findings"])
        true_totals.append(float(gold_audit["total_underpayment"]))
        if gold_audit.get("clean"):
            clean_rows += 1

        try:
            parsed = parse_payslip_text(row["prompt"])
            parse_ok += 1
            field_scores.append(field_accuracy(parsed, gold_payslip))
            parsed_rows.append(parsed)
            gold_rows.append(gold_payslip)
            audit = audit_payslip(parsed)
            pred_types.extend(f.error_type for f in audit.findings)
            pred_totals.append(audit.total_underpayment)
            if gold_audit.get("clean") and not audit.clean:
                clean_false_positives += 1
        except (ParseError, ValueError, KeyError):
            pred_totals.append(0.0)
            parsed_rows.append(None)
            gold_rows.append(gold_payslip)

    return {
        "path": str(path),
        "rows": len(records),
        "parse_success": round(parse_ok / len(records), 3) if records else 0.0,
        "field_accuracy": round(sum(field_scores) / len(field_scores), 3)
        if field_scores
        else 0.0,
        "field_f1": round(field_f1(parsed_rows, gold_rows, ALL_FIELDS), 3),
        "finding_f1": round(finding_f1(pred_types, true_types), 3),
        "rupee_mae": round(rupee_mae(pred_totals, true_totals), 2),
        "exact_total": round(exact_total(pred_totals, true_totals), 3),
        "clean_false_positive_rate": round(clean_false_positives / clean_rows, 3)
        if clean_rows
        else 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()
    reports = [evaluate(path) for path in args.paths]
    for report in reports:
        print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(reports, indent=2), encoding="utf-8")
        print(f"wrote {args.report}")


if __name__ == "__main__":
    main()
