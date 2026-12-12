"""Heuristic payslip parsers for the Stage 3 baseline.

This is deliberately *not* the model. It is a deterministic lower bound:
if a regex parser can already read the standard layout perfectly, the model
must earn its place on messy/independent layouts. The parser reads only the
rendered payslip text, never the gold JSON.
"""

from __future__ import annotations

import re

from ..schema import Employee, Employer, Line, Payslip

MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

INDEPENDENT_LABELS = {
    "BASIC": "Basic Salary",
    "DA": "Dearness Allowance",
    "HRA": "House Rent Allowance",
    "SPECIAL": "Special Allowance",
    "CONVEYANCE": "Conveyance",
    "OT": "Overtime",
    "PF": "Provident Fund (Employee)",
    "ESI": "ESI (Employee)",
    "PT": "Professional Tax",
    "TDS": "TDS",
    "LOAN": "Loan / Advance",
}


class ParseError(ValueError):
    pass


def extract_body(text: str) -> str:
    marker = "PAYSLIP\n-------\n"
    body = text.split(marker, 1)[1] if marker in text else text
    if "\n\nAUDIT JSON" in body:
        body = body.split("\n\nAUDIT JSON", 1)[0]
    return body.strip()


def _amount(text: str) -> float:
    return float(text.replace("₹", "").replace(",", "").strip())


def _month(pay_month: str) -> str:
    match = re.search(r"([A-Za-z]+)\s+(\d{4})", pay_month)
    if match and match.group(1).lower() in MONTHS:
        return f"{match.group(2)}-{MONTHS[match.group(1).lower()]:02d}"
    if re.fullmatch(r"\d{4}-\d{2}", pay_month.strip()):
        return pay_month.strip()
    raise ParseError(f"cannot parse pay month: {pay_month!r}")


def parse_standard(body: str) -> Payslip:
    lines = [line.rstrip() for line in body.splitlines()]
    text = "\n".join(lines)

    header = re.search(r"PAYSLIP — (.+)", text)
    if not header:
        raise ParseError("standard payslip header missing")
    pay_month = _month(header.group(1))
    employee_match = re.search(r"Employee: (.+) \((.+)\)", text)
    if not employee_match:
        raise ParseError("employee line missing")
    name, employee_id = employee_match.group(1), employee_match.group(2)
    uan = re.search(r"UAN: (\S+)", text)
    bank = re.search(r"Bank A/c: (\S+)", text)
    paid = re.search(r"Paid days: (\d+)/(\d+)", text)
    lop = re.search(r"LOP: (\d+)", text)
    ot_hours = re.search(r"Overtime hours: ([\d.]+)", text)
    if not paid:
        raise ParseError("paid days missing")

    earnings: list[Line] = []
    deductions: list[Line] = []
    gross = 0.0
    net = 0.0

    def parse_line(line: str) -> Line | None:
        if "₹" not in line:
            return None
        label, value = line.rsplit("₹", 1)
        label = label.strip()
        if not label:
            return None
        try:
            return Line(label, _amount(value))
        except ValueError:
            return None

    mode = None
    for line in lines:
        if line.strip() == "EARNINGS":
            mode = "earnings"
            continue
        if line.strip() == "DEDUCTIONS":
            mode = "deductions"
            continue
        if line.startswith("Gross Earnings"):
            gross = _amount(line.rsplit("₹", 1)[1])
            mode = None
            continue
        if line.startswith("Total Deductions"):
            mode = None
            continue
        if line.startswith("NET PAY"):
            net = _amount(line.rsplit("₹", 1)[1])
            mode = None
            continue
        if mode == "earnings":
            parsed = parse_line(line)
            if parsed:
                earnings.append(parsed)
        elif mode == "deductions":
            parsed = parse_line(line)
            if parsed:
                deductions.append(Line(parsed.label, parsed.amount, "deduction"))

    basic = next((line.amount for line in earnings if "basic" in line.label.lower()), 0.0)
    da = next(
        (line.amount for line in earnings if "dearness" in line.label.lower()),
        0.0,
    )

    return Payslip(
        employee=Employee(
            name=name,
            employee_id=employee_id,
            uan=uan.group(1) if uan else "",
            bank_account_masked=bank.group(1) if bank else "",
        ),
        employer=Employer(),
        pay_month=pay_month,
        paid_days=int(paid.group(1)),
        days_in_month=int(paid.group(2)),
        lop_days=int(lop.group(1)) if lop else 0,
        earnings=earnings,
        deductions=deductions,
        gross=gross,
        net=net,
        overtime_hours=float(ot_hours.group(1)) if ot_hours else 0.0,
        basic=basic,
        da=da,
        scheduled_employment="Unknown",
    )


def _pairs(segment: str) -> dict[str, str]:
    pairs: dict[str, str] = {}
    for part in segment.split("|"):
        if "=" in part:
            key, value = part.split("=", 1)
            pairs[key.strip().upper()] = value.strip()
    return pairs


def parse_independent(body: str) -> Payslip:
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if not lines or not lines[0].startswith("PAYSLIP|"):
        raise ParseError("independent header missing")
    pay_month = _month(lines[0].split("|", 1)[1])

    employee = next((line for line in lines if line.startswith("EMPLOYEE|")), "")
    employee_parts = employee.split("|")
    if len(employee_parts) < 3:
        raise ParseError("employee line missing")
    name, employee_id = employee_parts[1], employee_parts[2]
    employee_pairs = _pairs("|".join(employee_parts[3:]))
    uan = employee_pairs.get("UAN", "")
    bank = employee_pairs.get("BANK", "")

    attendance = _pairs(next((line for line in lines if line.startswith("ATTENDANCE|")), ""))
    paid = int(attendance.get("PAID", "0"))
    days = int(attendance.get("DAYS", "0"))
    lop = int(attendance.get("LOP", "0"))
    ot_hours = float(attendance.get("OT_HOURS", "0"))

    earnings_segment = next((line for line in lines if line.startswith("EARNINGS|")), "")
    deductions_segment = next((line for line in lines if line.startswith("DEDUCTIONS|")), "")
    totals = _pairs(next((line for line in lines if line.startswith("TOTALS|")), ""))

    earnings = [
        Line(INDEPENDENT_LABELS.get(key, key.title()), float(value))
        for key, value in _pairs(earnings_segment).items()
    ]
    deductions = [
        Line(INDEPENDENT_LABELS.get(key, key.title()), float(value), "deduction")
        for key, value in _pairs(deductions_segment).items()
    ]
    basic = next((line.amount for line in earnings if "basic" in line.label.lower()), 0.0)
    da = next(
        (line.amount for line in earnings if "dearness" in line.label.lower()),
        0.0,
    )
    if not earnings or not totals:
        raise ParseError("earnings/totals missing")

    return Payslip(
        employee=Employee(
            name=name,
            employee_id=employee_id,
            uan=uan,
            bank_account_masked=bank,
        ),
        employer=Employer(),
        pay_month=pay_month,
        paid_days=paid,
        days_in_month=days,
        lop_days=lop,
        earnings=earnings,
        deductions=deductions,
        gross=float(totals.get("GROSS", 0)),
        net=float(totals.get("NET", 0)),
        overtime_hours=ot_hours,
        basic=basic,
        da=da,
        scheduled_employment="Unknown",
    )


def parse_payslip_text(text: str) -> Payslip:
    body = extract_body(text)
    if body.startswith("PAYSLIP|"):
        return parse_independent(body)
    return parse_standard(body)
