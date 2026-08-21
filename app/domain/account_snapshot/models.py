from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SourceField:
    value: Any
    source: str = "api"
    original_key: str | None = None
    confidence: str = "alta"


@dataclass(frozen=True)
class RaceIdentity:
    track_api_name: SourceField
    season: SourceField | None = None
    race_number: SourceField | None = None
    track_id: SourceField | None = None


@dataclass(frozen=True)
class DriverData:
    name: SourceField
    concentration: SourceField | None = None
    talent: SourceField | None = None
    aggressiveness: SourceField | None = None
    experience: SourceField | None = None
    technical_insight: SourceField | None = None
    stamina: SourceField | None = None
    charisma: SourceField | None = None
    motivation: SourceField | None = None
    weight_kg: SourceField | None = None


@dataclass(frozen=True)
class CarPartData:
    canonical_name: str
    api_name: SourceField
    level: SourceField
    wear_pct: SourceField


@dataclass(frozen=True)
class CarData:
    parts: tuple[CarPartData, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class WeatherPeriod:
    period: str
    temperature_c: SourceField | None = None
    humidity_pct: SourceField | None = None
    condition: SourceField | None = None
    rain_probability_pct: SourceField | None = None


@dataclass(frozen=True)
class WeatherData:
    periods: tuple[WeatherPeriod, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class NormalizedAccountSnapshot:
    race: RaceIdentity
    driver: DriverData
    car: CarData
    weather: WeatherData | None
