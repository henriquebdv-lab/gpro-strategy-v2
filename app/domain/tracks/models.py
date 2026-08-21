from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TrackField:
    value: Any
    source: str
    source_version: str
    confidence: str = "media"


@dataclass(frozen=True)
class CommunityTrack:
    canonical_name: str
    api_name: str | None = None
    downforce: TrackField | None = None
    overtaking: TrackField | None = None
    suspension: TrackField | None = None
    fuel_category: TrackField | None = None
    tyre_wear_category: TrackField | None = None
    lap_km: TrackField | None = None
    laps: TrackField | None = None
    race_km: TrackField | None = None
    power: TrackField | None = None
    handling: TrackField | None = None
    acceleration: TrackField | None = None
    average_speed_kmh: TrackField | None = None
    corners: TrackField | None = None
    pit_seconds: TrackField | None = None
    grip: TrackField | None = None
    base_wings: TrackField | None = None
    base_engine: TrackField | None = None
    base_brakes: TrackField | None = None
    base_gear: TrackField | None = None
    base_suspension: TrackField | None = None
    base_fuel_l_per_km: TrackField | None = None
    wet_fuel_l_per_km: TrackField | None = None
    base_tyre_wear: TrackField | None = None
    parts_wear: dict[str, TrackField] = field(default_factory=dict)


@dataclass(frozen=True)
class TrackResolution:
    api_name: str
    canonical_name: str
    matched_by: str
    track: CommunityTrack | None
    missing_from_community_model: bool
