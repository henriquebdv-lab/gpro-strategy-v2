from app.domain.strategy import balanced_laps, calculate_strategy


def test_balanced_laps():
    assert balanced_laps(70, 2) == [24, 23, 23]


def test_strategy_output_is_explicit():
    result = calculate_strategy(
        track_name="Teste",
        total_laps=70,
        litres_per_lap=1.8,
        tyre_laps=25,
        margin_pct=5,
    )
    assert result["stops"] == 2
    assert len(result["stints"]) == 3
    assert all("gpro_target_litres" in stint for stint in result["stints"])
