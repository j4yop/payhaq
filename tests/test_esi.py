from payhaq.rules.esi import employee_esi, employer_esi, esi_applicable


def test_esi_applies_at_20k():
    assert esi_applicable(20_000)
    assert employee_esi(20_000) == 150
    assert employer_esi(20_000) == 650


def test_esi_stops_above_ceiling():
    assert not esi_applicable(21_001)
    assert employee_esi(21_001) == 0
    assert employer_esi(21_001) == 0
