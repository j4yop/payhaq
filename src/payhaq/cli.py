"""PayHaq command line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .eval.metrics import evaluate_records
from .rules.audit import audit_payslip
from .schema import Payslip
from .simulator.generate import TEMPLATES, generate_dataset


def _audit(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    payslip = Payslip.from_dict(data)
    audit = audit_payslip(payslip)
    print(json.dumps(audit.to_dict(), ensure_ascii=False, indent=2))
    print()
    print(audit.summary)


def _eval(path: Path) -> None:
    records = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    metrics = evaluate_records(records)
    print(json.dumps(metrics, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(prog="payhaq", description="PayHaq CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate a synthetic JSONL dataset")
    gen.add_argument("--rows", type=int, default=50)
    gen.add_argument("--out", type=Path, default=Path("data/demo.jsonl"))
    gen.add_argument("--clean-out", type=Path, default=None)
    gen.add_argument("--seed", type=int, default=42)
    gen.add_argument("--template", choices=TEMPLATES, default="standard")
    gen.add_argument("--noisy-variant", choices=["train", "test"], default="train")
    gen.add_argument("--id-prefix", default="payhaq")
    gen.add_argument("--split-name", default="train")

    audit = sub.add_parser("audit", help="Audit one payslip JSON")
    audit.add_argument("path", type=Path)

    ev = sub.add_parser("eval", help="Evaluate the rule engine on a JSONL dataset")
    ev.add_argument("path", type=Path)

    args = parser.parse_args()
    if args.command == "generate":
        stats = generate_dataset(
            args.rows,
            args.out,
            args.clean_out,
            seed=args.seed,
            template=args.template,
            noisy_variant=args.noisy_variant,
            id_prefix=args.id_prefix,
            split_name=args.split_name,
        )
        print(json.dumps(stats, indent=2))
    elif args.command == "audit":
        _audit(args.path)
    elif args.command == "eval":
        _eval(args.path)


if __name__ == "__main__":
    main()
