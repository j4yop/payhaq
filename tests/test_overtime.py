from payhaq.rules.overtime import ordinary_hourly_rate, overtime_pay


def test_ordinary_rate():
    assert ordinary_hourly_rate(30_000, 0, 30) == 125.0


def test_overtime_is_double():
    assert overtime_pay(30_000, 0, 30, 10) == 2_500.0
