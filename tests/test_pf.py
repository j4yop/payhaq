from payhaq.rules.pf import employee_pf, pf_wages


def test_pf_below_ceiling():
    assert pf_wages(20_000, 0) == 20_000
    assert employee_pf(20_000, 0) == 2_400


def test_pf_hits_ceiling():
    assert pf_wages(20_000, 10_000) == 25_000
    assert employee_pf(20_000, 10_000) == 3_000


def test_pf_consent_for_higher_wages():
    assert employee_pf(20_000, 10_000, consent=True) == 3_600
