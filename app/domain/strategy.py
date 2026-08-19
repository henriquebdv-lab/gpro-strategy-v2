import math

from .fuel import build_stint


def balanced_laps(total_laps: int, stops: int) -> list[int]:
    if total_laps <= 0:
        raise ValueError("total_laps deve ser maior que zero")
    if stops < 0:
        raise ValueError("stops nao pode ser negativo")
    stints = stops + 1
    base, remainder = divmod(total_laps, stints)
    return [base + (1 if index < remainder else 0) for index in range(stints)]


def minimum_stops(total_laps: int, max_tyre_laps: int, litres_per_lap: float, margin_pct: float) -> int:
    if max_tyre_laps <= 0:
        raise ValueError("max_tyre_laps deve ser maior que zero")
    fuel_laps = math.floor(180 / (litres_per_lap * (1 + margin_pct / 100)))
    stint_limit = min(max_tyre_laps, fuel_laps)
    if stint_limit <= 0:
        raise ValueError("autonomia de stint invalida")
    return max(0, math.ceil(total_laps / stint_limit) - 1)


def calculate_strategy(
    *,
    track_name: str,
    total_laps: int,
    litres_per_lap: float,
    tyre_laps: int,
    margin_pct: float = 5.0,
    compound: str = "Medio",
    fuel_source: str = "entrada manual",
    tyre_source: str = "modelo comunitario",
    confidence: str = "baixa",
) -> dict:
    stops = minimum_stops(total_laps, tyre_laps, litres_per_lap, margin_pct)
    laps_plan = balanced_laps(total_laps, stops)
    stints = [build_stint(laps, litres_per_lap, margin_pct) for laps in laps_plan]
    return {
        "track_name": track_name,
        "compound": compound,
        "stops": stops,
        "stints": stints,
        "viable": all(stint["viable"] for stint in stints),
        "fuel_source": fuel_source,
        "tyre_source": tyre_source,
        "confidence": confidence,
    }
