from dataclasses import dataclass


@dataclass(frozen=True)
class CalibrationObservation:
    profile_id: int
    metric: str
    predicted_value: float
    measured_value: float
    season: int
    race_number: int
    track_name: str
    comparable: bool
    comparison_reason: str


@dataclass(frozen=True)
class CalibrationResult:
    metric: str
    factor: float
    observations_used: int
    confidence: str
    source: str = "personal_calibration"
