from dataclasses import dataclass

from .errors import RaceAnalysisError
from .models import RaceAnalysisData


@dataclass(frozen=True)
class FuelConsumptionMeasurement:
    litres_used: float
    laps: int
    race_km: float
    litres_per_lap: float
    litres_per_km: float
    source: str = "race_analysis_measured"
    confidence: str = "alta"


def calculate_fuel_measurement(
    analysis: RaceAnalysisData,
    *,
    total_laps: int,
    race_km: float,
) -> FuelConsumptionMeasurement:
    if total_laps <= 0 or race_km <= 0:
        raise RaceAnalysisError("total_laps e race_km devem ser maiores que zero")

    supplied = 0.0
    remaining = 0.0
    has_supply = False
    for stint in analysis.stints:
        if stint.start_fuel is not None:
            supplied += stint.start_fuel.litres
            has_supply = True
        if stint.refilled_to is not None:
            supplied += stint.refilled_to.litres
            has_supply = True
        if stint.fuel_left is not None:
            remaining += stint.fuel_left.litres
        if stint.finish_fuel is not None:
            remaining += stint.finish_fuel.litres

    if not has_supply:
        raise RaceAnalysisError("Race Analysis nao contem combustivel fornecido")
    litres_used = round(supplied - remaining, 2)
    if litres_used <= 0:
        raise RaceAnalysisError("Consumo calculado deve ser maior que zero")

    return FuelConsumptionMeasurement(
        litres_used=litres_used,
        laps=total_laps,
        race_km=race_km,
        litres_per_lap=round(litres_used / total_laps, 4),
        litres_per_km=round(litres_used / race_km, 5),
    )
