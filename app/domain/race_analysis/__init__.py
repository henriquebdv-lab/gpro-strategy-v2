from .deduplication import ensure_not_duplicate
from .errors import (
    DuplicateRaceAnalysisError,
    RaceAnalysisError,
    RaceIdentityMismatchError,
    UnknownFuelUnitError,
)
from .fuel_units import TANK_CAPACITY_LITRES, convert_fuel_value
from .metrics import FuelConsumptionMeasurement, calculate_fuel_measurement
from .models import ConvertedFuelValue, RaceAnalysisData, RaceStint
from .parser import parse_race_analysis

__all__ = [
    "ConvertedFuelValue",
    "DuplicateRaceAnalysisError",
    "FuelConsumptionMeasurement",
    "RaceAnalysisData",
    "RaceAnalysisError",
    "RaceIdentityMismatchError",
    "RaceStint",
    "TANK_CAPACITY_LITRES",
    "UnknownFuelUnitError",
    "calculate_fuel_measurement",
    "convert_fuel_value",
    "ensure_not_duplicate",
    "parse_race_analysis",
]
