from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ConvertedFuelValue:
    field_name: str
    original_value: float
    original_unit: str
    litres: float
    conversion_description: str
    source: str = "race_analysis_api"
    confidence: str = "alta"


@dataclass(frozen=True)
class RaceStint:
    stint_number: int
    start_lap: int | None = None
    end_lap: int | None = None
    start_fuel: ConvertedFuelValue | None = None
    fuel_left: ConvertedFuelValue | None = None
    refilled_to: ConvertedFuelValue | None = None
    finish_fuel: ConvertedFuelValue | None = None
    tyre_left_pct: float | None = None
    compound: str | None = None


@dataclass(frozen=True)
class RaceAnalysisData:
    profile_id: int
    season: int
    race_number: int
    track_name: str
    raw_sha256: str
    raw_json_path: str
    stints: tuple[RaceStint, ...] = field(default_factory=tuple)
    source_type: str = "race_analysis_api"
    source_version: str = "gpro_public_api"
    original_payload: Any = None
