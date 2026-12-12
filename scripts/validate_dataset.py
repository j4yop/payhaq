"""Validate a PayHaq extraction JSONL dataset and print a coverage report.

The model target (`completion`) is a structured Payslip. The audit is stored
in `meta.gold_audit`. Validation replays the rule engine on the extraction
and checks that it matches the stored audit.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from payhaq.rules.audit import audit_payslip
from payhaq.schema import Payslip

REQUIRED_RECORD = {"id", "prompt", "completion", "meta", "payslip"}
REQUIRED_AUDIT = {"findings", "total_underpayment", "clean", "summary"}
REQUIRED_PAYSLIP = {"employee", "employer", "earnings", "deductions", "gross", "net", "basic", "da"}


def validate(path: Path) -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    errors: list[str] = []
    ids: set[str] = set()
    error_types: Counter[str] = Counter()
    clean = 0
    total_owed: list[float] = []
    replay_errors = 0

    for i, row in enumerate(rows):
        missing = REQUIRED_RECORD - set(row)
        if missing:
            errors.append(f"row {i}: missing {sorted(missing)}")
            continue
        if row["id"] in ids:
            errors.append(f"row {i}: duplicate id {row['id']}")
        ids.add(row["id"])

        try:
            extraction = json.loads(row["completion"])
        except ValueError as exc:
            errors.append(f"row {i}: completion is not JSON: {exc}")
            continue
        missing_payslip = REQUIRED_PAYSLIP - set(extraction)
        if missing_payslip:
            errors.append(f"row {i}: extraction missing {sorted(missing_payslip)}")

        gold = row["meta"].get("gold_audit", {})
        missing_audit = REQUIRED_AUDIT - set(gold)
        if missing_audit:
            errors.append(f"row {i}: gold audit missing {sorted(missing_audit)}")
            continue
        if gold.get("clean"):
            clean += 1
            if gold.get("findings"):
                errors.append(f"row {i}: clean gold audit has findings")
            if gold.get("total_underpayment") != 0:
                errors.append(f"row {i}: clean gold audit has total != 0")
        else:
            total_owed.append(float(gold.get("total_underpayment", 0)))

        for finding in gold.get("findings", []):
            error_types[finding.get("error_type", "UNKNOWN")] += 1
            if float(finding.get("delta", 0)) < 0:
                errors.append(f"row {i}: negative delta {finding}")

        # Replay the rule engine on the stored extraction and compare.
        try:
            replay = audit_payslip(Payslip.from_dict(row["payslip"]))
            replay_types = {f.error_type for f in replay.findings}
            gold_types = {f["error_type"] for f in gold.get("findings", [])}
            if replay_types != gold_types:
                replay_errors += 1
        except (TypeError, ValueError, KeyError) as exc:
            errors.append(f"row {i}: replay failed: {exc}")

        payslip = row["payslip"]
        if float(payslip.get("gross", 0)) <= 0:
            errors.append(f"row {i}: gross <= 0")
        if float(payslip.get("net", 0)) <= 0:
            errors.append(f"row {i}: net <= 0")
        if "PAYSLIP" not in row["prompt"]:
            errors.append(f"row {i}: prompt missing payslip body")

    return {
        "path": str(path),
        "rows": len(rows),
        "clean": clean,
        "error": len(rows) - clean,
        "clean_rate": round(clean / len(rows), 3) if rows else 0,
        "error_types": dict(error_types),
        "mean_owed_error_rows": round(sum(total_owed) / len(total_owed), 2) if total_owed else 0,
        "label_replay_errors": replay_errors,
        "errors": errors[:20],
        "error_count": len(errors),
    }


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
