"""Gold cases for the PayHaq rule engine.

These are regression fixtures, not the product logic. The expected amounts
are written out explicitly so a change in a rule is caught immediately.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from payhaq.schema import Payslip
from payhaq.simulator.errors import (
    inject_esi_wrongly_deducted,
    inject_form_v_missing,
    inject_overtime_not_double,
    inject_pf_wrong_base,
    inject_professional_tax_wrong,
    inject_unauthorized_deduction,
)
from payhaq.simulator.payroll import build_payslip
from payhaq.simulator.profiles import Profile


def base_profile(**overrides) -> Profile:
    profile = Profile(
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
    return replace(profile, **overrides)


@dataclass
class GoldCase:
    name: str
    payslip: Payslip
    expected_types: set[str]
    expected_total: float


def clean(name: str, **overrides) -> GoldCase:
    return GoldCase(
        name=name,
        payslip=build_payslip(base_profile(**overrides)),
        expected_types=set(),
        expected_total=0.0,
    )


def broken(
    name: str,
    injector,
    expected_types: set[str],
    expected_total: float,
    **overrides,
) -> GoldCase:
    payslip, _ = injector(build_payslip(base_profile(**overrides)))
    return GoldCase(
        name=name,
        payslip=payslip,
        expected_types=expected_types,
        expected_total=expected_total,
    )


def build_cases() -> list[GoldCase]:
    cases: list[GoldCase] = []

    # 10 clean cases: month, wage, overtime, zone, DA, ceiling.
    cases.append(clean("clean_standard"))
    cases.append(clean("clean_february", month=2))
    cases.append(clean("clean_low_wage", basic=11_000, da=0, special_allowance=3_000))
    cases.append(clean("clean_no_overtime", overtime_hours=0))
    cases.append(clean("clean_high_overtime", overtime_hours=20))
    cases.append(
        clean(
            "clean_high_salary",
            basic=50_000,
            da=5_000,
            hra=20_000,
            special_allowance=8_000,
            overtime_hours=0,
        )
    )
    cases.append(clean("clean_zero_da", da=0))
    cases.append(clean("clean_zone2_semi", zone="Zone 2", skill_category="Semi-skilled"))
    cases.append(clean("clean_zone3_unskilled", zone="Zone 3", skill_category="Unskilled"))
    cases.append(
        clean(
            "clean_high_pf_ceiling",
            basic=50_000,
            da=10_000,
            hra=20_000,
            special_allowance=8_000,
            overtime_hours=0,
        )
    )

    # 10 error cases, including the exact headline deltas.
    cases.append(
        broken(
            "pf_wrong_base",
            inject_pf_wrong_base,
            {"pf_wrong_base"},
            3_816.0,
        )
    )
    cases.append(
        broken(
            "esi_wrongly_deducted",
            inject_esi_wrongly_deducted,
            {"esi_wrongly_deducted"},
            426.0,
        )
    )
    cases.append(
        broken(
            "professional_tax_wrong",
            inject_professional_tax_wrong,
            {"professional_tax_wrong"},
            100.0,
        )
    )
    cases.append(
        broken(
            "overtime_not_double",
            inject_overtime_not_double,
            {"overtime_not_double"},
            1_100.0,
        )
    )
    cases.append(
        broken(
            "unauthorized_deduction",
            inject_unauthorized_deduction,
            {"unauthorized_deduction"},
            500.0,
        )
    )
    cases.append(
        broken(
            "form_v_missing",
            inject_form_v_missing,
            {"form_v_missing_fields"},
            0.0,
        )
    )

    pf_ot, _ = inject_overtime_not_double(inject_pf_wrong_base(build_payslip(base_profile()))[0])
    cases.append(
        GoldCase(
            "pf_plus_overtime",
            pf_ot,
            {"pf_wrong_base", "overtime_not_double"},
            4_916.0,
        )
    )
    pf_un, _ = inject_unauthorized_deduction(inject_pf_wrong_base(build_payslip(base_profile()))[0])
    cases.append(
        GoldCase(
            "pf_plus_unauthorized",
            pf_un,
            {"pf_wrong_base", "unauthorized_deduction"},
            4_316.0,
        )
    )
    esi_pt, _ = inject_professional_tax_wrong(
        inject_esi_wrongly_deducted(build_payslip(base_profile()))[0]
    )
    cases.append(
        GoldCase(
            "esi_plus_pt",
            esi_pt,
            {"esi_wrongly_deducted", "professional_tax_wrong"},
            526.0,
        )
    )
    ot_un, _ = inject_unauthorized_deduction(
        inject_overtime_not_double(build_payslip(base_profile()))[0]
    )
    cases.append(
        GoldCase(
            "overtime_plus_unauthorized",
            ot_un,
            {"overtime_not_double", "unauthorized_deduction"},
            1_600.0,
        )
    )

    return cases
