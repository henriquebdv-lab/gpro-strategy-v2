from app.domain.fuel import build_stint, litres_required


def test_exactly_180_is_viable():
    assert litres_required(50, 3.6, 0) == 180
    stint = build_stint(50, 3.6, 0)
    assert stint["viable"] is True
    assert stint["deficit_litres"] == 0


def test_above_180_has_deficit():
    stint = build_stint(50, 3.9, 0)
    assert stint["required_litres"] == 195
    assert stint["gpro_target_litres"] == 180
    assert stint["deficit_litres"] == 15
    assert stint["viable"] is False
