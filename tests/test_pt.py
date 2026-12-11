from payhaq.rules.pt import karnataka_pt


def test_pt_below_threshold():
    assert karnataka_pt(24_999, 11) == 0


def test_pt_at_threshold():
    assert karnataka_pt(25_000, 11) == 200


def test_pt_february():
    assert karnataka_pt(25_000, 2) == 300
