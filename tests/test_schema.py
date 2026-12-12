from payhaq.schema import Payslip


def test_from_dict_tolerates_empty_numeric_strings():
    data = {
        "employee": {"name": "Test", "uan": ""},
        "employer": {},
        "days_in_month": "30",
        "paid_days": "",
        "lop_days": None,
        "earnings": [{"label": "Basic Salary", "amount": ""}],
        "deductions": [],
        "gross": "31600.00",
        "net": "29000.00",
        "overtime_hours": "",
        "overtime_rate": None,
        "basic": "20000",
        "da": "",
    }
    payslip = Payslip.from_dict(data)
    assert payslip.days_in_month == 30
    assert payslip.paid_days == 0
    assert payslip.gross == 31_600.0
    assert payslip.net == 29_000.0
    assert payslip.basic == 20_000.0
    assert payslip.da == 0.0
    assert payslip.earnings[0].amount == 0.0
