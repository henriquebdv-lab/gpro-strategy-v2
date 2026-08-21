from dataclasses import dataclass


@dataclass(frozen=True)
class CarPartState:
    canonical_name: str
    level: int
    wear_before_pct: float


@dataclass(frozen=True)
class PartWearProjection:
    canonical_name: str
    level: int
    wear_before_pct: float
    projected_increment_pct: float
    wear_after_pct: float
    threshold_status: str
    source: str
    source_version: str
    confidence: str
    adjustment_factor: float
    adjustment_description: str


@dataclass(frozen=True)
class PartsWearProjectionResult:
    profile_id: int
    season: int
    race_number: int
    track_name: str
    projections: tuple[PartWearProjection, ...]
    source_summary: str
    confidence: str
