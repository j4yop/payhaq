"""Generate a synthetic PayHaq extraction dataset in JSONL format.

The model's target is the **structured Payslip**, not the audit. A
deterministic rule engine audits the extracted payslip. That division keeps
the model on extraction and the calculator on arithmetic.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from ..rules.audit import audit_payslip
from .adversarial import render_adversarial
from .errors import inject_random_error
from .independent import render_independent
from .noisy import render_noisy
from .payroll import build_payslip
from .profiles import random_profile
from .render import render_compact, render_text

TEMPLATES = ["standard", "compact", "independent", "noisy", "adversarial"]

SYSTEM_PROMPT = (
    "You are PayHaq's payslip extractor. Read the payslip and return ONE JSON "
    "object matching the PayHaq Payslip schema: "
    "{employee:{name,employee_id,designation,department,date_of_joining,pan,uan,"
    "esi_number,bank_account_masked}, employer:{name,address,pf_code,esic_code}, "
    "pay_month,pay_date,days_in_month,paid_days,lop_days, "
    "earnings:[{label,amount,kind}], deductions:[{label,amount,kind}], "
    "employer_contributions:[{label,amount,kind}], gross,net,overtime_hours,"
    "overtime_rate,state,zone,scheduled_employment,skill_category,basic,da}. "
    "Copy the numbers from the payslip. Do not compute an audit; a deterministic "
    "engine does that. Never invent a number. Return only the JSON object."
)


def build_prompt(payslip, template: str = "standard", noisy_variant: str = "train") -> str:
    if template == "compact":
        body = render_compact(payslip)
    elif template == "independent":
        body = render_independent(payslip)
    elif template == "noisy":
        body = render_noisy(payslip, variant=noisy_variant)
    elif template == "adversarial":
        body = render_adversarial(payslip)
    else:
        body = render_text(payslip)
    return f"{SYSTEM_PROMPT}\n\nPAYSLIP\n-------\n{body}\n\nPAYSLIP JSON\n-----------"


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
    split_name: str = "train",
) -> dict[str, int]:
    out.parent.mkdir(parents=True, exist_ok=True)
    if clean_out:
        clean_out.parent.mkdir(parents=True, exist_ok=True)

    stats = {"rows": 0, "clean": 0, "error": 0}
    with out.open("w", encoding="utf-8") as fh, (
        clean_out.open("w", encoding="utf-8") if clean_out else _nullcontext()
    ) as clean_fh:
        for i in range(rows):
            # Disjoint RNG streams per split; `seed + i` leaks prompts across
            # splits when two splits use nearby seeds.
            rng = random.Random(f"{split_name}:{seed}:{i}")
            low_wage = rng.random() < 0.20
            profile = random_profile(rng, low_wage=low_wage)
            payslip = build_payslip(profile)

            if rng.random() >= clean_rate:
                payslip, _injected = inject_random_error(payslip, rng)

            audit = audit_payslip(payslip)
            prompt = build_prompt(payslip, template, noisy_variant)
            completion = json.dumps(payslip.to_dict(), ensure_ascii=False, indent=2)
            record = {
                "id": f"{id_prefix}-{i:06d}",
                "prompt": prompt,
                "completion": completion,
                "meta": {
                    "template": template,
                    "split": split_name,
                    "clean": audit.clean,
                    "error_types": [f.error_type for f in audit.findings],
                    "total_underpayment": audit.total_underpayment,
                    "low_wage": low_wage,
                    "gold_audit": audit.to_dict(),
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
    parser.add_argument("--template", choices=TEMPLATES, default="standard")
    parser.add_argument("--noisy-variant", choices=["train", "test"], default="train")
    parser.add_argument("--id-prefix", default="payhaq")
    parser.add_argument("--split-name", default="train")
    parser.add_argument("--clean-rate", type=float, default=0.25)
    args = parser.parse_args()

    stats = generate_dataset(
        args.rows,
        args.out,
        args.clean_out,
        seed=args.seed,
        template=args.template,
        clean_rate=args.clean_rate,
        noisy_variant=args.noisy_variant,
        id_prefix=args.id_prefix,
        split_name=args.split_name,
    )
    print(json.dumps(stats, indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
