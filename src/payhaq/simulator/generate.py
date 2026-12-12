"""Generate a synthetic PayHaq dataset in JSONL format."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from ..rules.audit import audit_payslip
from .errors import inject_random_error
from .independent import render_independent
from .noisy import render_noisy
from .payroll import build_payslip
from .profiles import random_profile
from .render import render_compact, render_text

SYSTEM_PROMPT = (
    "You are PayHaq, an Indian payslip auditor. Audit the payslip against the "
    "Code on Wages 2019, the Code on Social Security 2020, Karnataka "
    "professional tax, Karnataka minimum wages, and Form V. Return a single "
    "JSON object with: findings (array of {error_type, expected, actual, delta, "
    "rule, evidence, confidence}), total_underpayment (number), clean (boolean), "
    "summary (string). Positive delta means money owed to the employee. If the "
    "payslip is clean, return clean=true and no findings. Never invent a number. "
    "This is an audit, not legal advice."
)


def build_prompt(payslip, template: str = "standard", noisy_variant: str = "train") -> str:
    if template == "compact":
        body = render_compact(payslip)
    elif template == "independent":
        body = render_independent(payslip)
    elif template == "noisy":
        body = render_noisy(payslip, variant=noisy_variant)
    else:
        body = render_text(payslip)
    return f"{SYSTEM_PROMPT}\n\nPAYSLIP\n-------\n{body}\n\nAUDIT JSON\n----------"


def generate_dataset(
    rows: int,
    out: Path,
    clean_out: Path | None = None,
    *,
    seed: int = 42,
    template: str = "standard",
    clean_rate: float = 0.25,
    noisy_variant: str = "train",
    id_prefix: str = "payhaq",
) -> dict[str, int]:
    out.parent.mkdir(parents=True, exist_ok=True)
    if clean_out:
        clean_out.parent.mkdir(parents=True, exist_ok=True)

    stats = {"rows": 0, "clean": 0, "error": 0}
    with out.open("w", encoding="utf-8") as fh, (
        clean_out.open("w", encoding="utf-8") if clean_out else _nullcontext()
    ) as clean_fh:
        for i in range(rows):
            rng = random.Random(seed + i)
            low_wage = rng.random() < 0.20
            profile = random_profile(rng, low_wage=low_wage)
            payslip = build_payslip(profile)

            if rng.random() >= clean_rate:
                payslip, _injected = inject_random_error(payslip, rng)

            audit = audit_payslip(payslip)
            prompt = build_prompt(payslip, template, noisy_variant)
            completion = json.dumps(audit.to_dict(), ensure_ascii=False, indent=2)
            record = {
                "id": f"{id_prefix}-{i:06d}",
                "prompt": prompt,
                "completion": completion,
                "meta": {
                    "template": template,
                    "clean": audit.clean,
                    "error_types": [f.error_type for f in audit.findings],
                    "total_underpayment": audit.total_underpayment,
                    "low_wage": low_wage,
                },
                "payslip": payslip.to_dict(),
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            stats["rows"] += 1
            if audit.clean:
                stats["clean"] += 1
                if clean_fh:
                    clean_fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            else:
                stats["error"] += 1
    return stats


class _nullcontext:
    def __enter__(self):
        return None

    def __exit__(self, *args):
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic PayHaq payslips.")
    parser.add_argument("--rows", type=int, default=50)
    parser.add_argument("--out", type=Path, default=Path("data/demo.jsonl"))
    parser.add_argument("--clean-out", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--template", choices=["standard", "compact"], default="standard")
    parser.add_argument("--clean-rate", type=float, default=0.25)
    args = parser.parse_args()

    stats = generate_dataset(
        args.rows,
        args.out,
        args.clean_out,
        seed=args.seed,
        template=args.template,
        clean_rate=args.clean_rate,
    )
    print(json.dumps(stats, indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
