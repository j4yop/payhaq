"""Create the three inspectable samples used by the demo and tests."""

from __future__ import annotations

import json
from pathlib import Path

from payhaq.simulator.errors import inject_overtime_not_double, inject_pf_wrong_base
from payhaq.simulator.payroll import build_payslip
from payhaq.simulator.profiles import Profile

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples"

PROFILE = Profile(
    name="Ravi Kumar",
    employee_id="EMP-1042",
    designation="Software Engineer",
    department="Engineering",
    basic=30_000.0,
    da=3_000.0,
    hra=12_000.0,
    special_allowance=8_000.0,
    conveyance=1_600.0,
    overtime_hours=8.0,
    days_in_month=30,
    paid_days=30,
    lop_days=0,
    zone="Zone 1",
    skill_category="Skilled",
    tds=2_000.0,
    loan=0.0,
    month=11,
    year=2026,
)


def main() -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)

    clean = build_payslip(PROFILE)
    pf_error, _ = inject_pf_wrong_base(clean)
    ot_error, _ = inject_overtime_not_double(clean)

    for name, payslip in [
        ("clean_payslip", clean),
        ("pf_error_payslip", pf_error),
        ("overtime_error_payslip", ot_error),
    ]:
        path = SAMPLES / f"{name}.json"
        path.write_text(
            json.dumps(payslip.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
