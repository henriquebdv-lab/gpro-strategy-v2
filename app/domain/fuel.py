import math

TANK_CAPACITY_L = 180


def litres_required(laps: int, litres_per_lap: float, margin_pct: float) -> int:
    if laps <= 0:
        return 0
    if litres_per_lap <= 0:
        raise ValueError("litres_per_lap deve ser maior que zero")
    if margin_pct < 0:
        raise ValueError("margin_pct nao pode ser negativa")
    return math.ceil(laps * litres_per_lap * (1 + margin_pct / 100))


def build_stint(laps: int, litres_per_lap: float, margin_pct: float) -> dict:
    required = litres_required(laps, litres_per_lap, margin_pct)
    loadable = min(required, TANK_CAPACITY_L)
    return {
        "laps": laps,
        "required_litres": required,
        "gpro_target_litres": loadable,
        "deficit_litres": max(0, required - TANK_CAPACITY_L),
        "viable": required <= TANK_CAPACITY_L,
    }
