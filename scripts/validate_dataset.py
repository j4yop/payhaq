"""Validate a PayHaq JSONL dataset and print a coverage report."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

REQUIRED_RECORD = {"id", "prompt", "completion", "meta", "payslip"}
REQUIRED_AUDIT = {"findings", "total_underpayment", "clean", "summary"}
REQUIRED_FINDING = {"error_type", "expected", "actual", "delta", "rule", "evidence"}


def validate(path: Path) -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    errors: list[str] = []
    ids: set[str] = set()
    error_types: Counter[str] = Counter()
    clean = 0
    total_owed: list[float] = []

    for i, row in enumerate(rows):
        missing = REQUIRED_RECORD - set(row)
        if missing:
            errors.append(f"row {i}: missing {sorted(missing)}")
            continue
        if row["id"] in ids:
            errors.append(f"row {i}: duplicate id {row['id']}")
        ids.add(row["id"])

        try:
            audit = json.loads(row["completion"])
        except ValueError as exc:
            errors.append(f"row {i}: completion is not JSON: {exc}")
            continue

        missing_audit = REQUIRED_AUDIT - set(audit)
        if missing_audit:
            errors.append(f"row {i}: audit missing {sorted(missing_audit)}")
        if audit.get("clean"):
            clean += 1
            if audit.get("findings"):
                errors.append(f"row {i}: clean row has findings")
            if audit.get("total_underpayment") != 0:
                errors.append(f"row {i}: clean row has total != 0")
        else:
            if not audit.get("findings"):
                errors.append(f"row {i}: non-clean row has no findings")
            total_owed.append(float(audit.get("total_underpayment", 0)))

        for finding in audit.get("findings", []):
            missing_finding = REQUIRED_FINDING - set(finding)
            if missing_finding:
                errors.append(f"row {i}: finding missing {sorted(missing_finding)}")
            error_types[finding.get("error_type", "UNKNOWN")] += 1
            if float(finding.get("delta", 0)) < 0:
                errors.append(f"row {i}: negative delta {finding}")

        payslip = row["payslip"]
        if float(payslip.get("gross", 0)) <= 0:
            errors.append(f"row {i}: gross <= 0")
        if float(payslip.get("net", 0)) <= 0:
            errors.append(f"row {i}: net <= 0")
        if "PAYSLIP" not in row["prompt"]:
            errors.append(f"row {i}: prompt missing payslip body")

    report = {
        "path": str(path),
        "rows": len(rows),
        "clean": clean,
        "error": len(rows) - clean,
        "clean_rate": round(clean / len(rows), 3) if rows else 0,
        "error_types": dict(error_types),
        "error_rows_with_zero_owed": sum(1 for x in total_owed if x == 0),
        "mean_owed_error_rows": round(sum(total_owed) / len(total_owed), 2) if total_owed else 0,
        "errors": errors[:20],
        "error_count": len(errors),
    }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    reports = [validate(p) for p in args.paths]
    for report in reports:
        print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(reports, indent=2), encoding="utf-8")
        print(f"wrote {args.report}")


if __name__ == "__main__":
    main()
