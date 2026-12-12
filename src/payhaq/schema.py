"""Core data model for PayHaq.

The schema is deliberately plain: dataclasses, standard library only, JSON-ready.
It is the contract between the simulator, the rule engine, the model, and the demo.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or (isinstance(value, str) and not value.strip()):
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or (isinstance(value, str) and not value.strip()):
            return default
        return int(float(value))
    except (TypeError, ValueError):
        return default


@dataclass
class Employee:
    name: str = "Ravi Kumar"
    employee_id: str = "EMP-0001"
    designation: str = "Software Engineer"
    department: str = "Engineering"
    date_of_joining: str = "2024-04-01"
    pan: str = "XXXXX1234X"
    uan: str = "100000000000"
    esi_number: str = ""
    bank_account_masked: str = "XXXXXX1234"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Employee:
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class Employer:
    name: str = "Acme Technologies Pvt Ltd"
    address: str = "Bengaluru, Karnataka"
    pf_code: str = "KN/BNG/0000000"
    esic_code: str = "00000000000000000"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Employer:
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class Line:
    """A single earning, deduction, or employer contribution line."""

    label: str
    amount: float
    kind: str = "earning"  # earning | deduction | employer

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Line:
        return cls(
            label=str(data.get("label", "")),
            amount=_to_float(data.get("amount")),
            kind=str(data.get("kind", "earning")),
        )


@dataclass
class Payslip:
    employee: Employee
    employer: Employer
    pay_month: str = "2026-11"
    pay_date: str = "2026-11-30"
    days_in_month: int = 30
    paid_days: int = 30
    lop_days: int = 0
    earnings: list[Line] = field(default_factory=list)
    deductions: list[Line] = field(default_factory=list)
    employer_contributions: list[Line] = field(default_factory=list)
    gross: float = 0.0
    net: float = 0.0
    overtime_hours: float = 0.0
    overtime_rate: float = 0.0
    state: str = "Karnataka"
    zone: str = "Zone 1"
    scheduled_employment: str = "Shops and Commercial Establishments"
    skill_category: str = "Skilled"
    basic: float = 0.0
    da: float = 0.0
    # Optional annual / statutory context
    lwf_applicable: bool = True
    pf_consent_for_higher_wages: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Payslip:
        return cls(
            employee=Employee.from_dict(data.get("employee", {})),
            employer=Employer.from_dict(data.get("employer", {})),
            pay_month=data.get("pay_month", "2026-11"),
            pay_date=data.get("pay_date", "2026-11-30"),
            days_in_month=_to_int(data.get("days_in_month"), 30),
            paid_days=_to_int(data.get("paid_days"), 0),
            lop_days=_to_int(data.get("lop_days"), 0),
            earnings=[Line.from_dict(x) for x in data.get("earnings", [])],
            deductions=[Line.from_dict(x) for x in data.get("deductions", [])],
            employer_contributions=[
                Line.from_dict(x) for x in data.get("employer_contributions", [])
            ],
            gross=_to_float(data.get("gross")),
            net=_to_float(data.get("net")),
            overtime_hours=_to_float(data.get("overtime_hours")),
            overtime_rate=_to_float(data.get("overtime_rate")),
            state=data.get("state", "Karnataka"),
            zone=data.get("zone", "Zone 1"),
            scheduled_employment=data.get(
                "scheduled_employment", "Shops and Commercial Establishments"
            ),
            skill_category=data.get("skill_category", "Skilled"),
            basic=_to_float(data.get("basic")),
            da=_to_float(data.get("da")),
            lwf_applicable=bool(data.get("lwf_applicable", True)),
            pf_consent_for_higher_wages=bool(
                data.get("pf_consent_for_higher_wages", False)
            ),
        )


@dataclass
class Finding:
    error_type: str
    expected: float
    actual: float
    delta: float  # positive = amount owed to the employee
    rule: str
    evidence: str
    confidence: float = 0.9

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Audit:
    findings: list[Finding] = field(default_factory=list)
    total_underpayment: float = 0.0
    clean: bool = True
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "findings": [f.to_dict() for f in self.findings],
            "total_underpayment": round(self.total_underpayment, 2),
            "clean": self.clean,
            "summary": self.summary,
        }


def set_line_amount(
    lines: list[Line],
    needle: str,
    amount: float,
    kind: str = "deduction",
) -> None:
    """Set the first matching line's amount, or append a new line."""

    for line in lines:
        if needle in line.label.lower():
            line.amount = round(float(amount), 2)
            return
    lines.append(Line(needle.title(), round(float(amount), 2), kind))


def line_amount(lines: list[Line], *needles: str) -> float:
    """Return the first matching line amount, or 0.0.

    Matching is case-insensitive substring matching, which is deliberately
    forgiving: payroll vendors label the same deduction differently.
    """

    lowered = [n.lower() for n in needles]
    for line in lines:
        label = line.label.lower()
        if any(n in label for n in lowered):
            return float(line.amount)
    return 0.0
