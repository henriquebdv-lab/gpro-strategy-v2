from dataclasses import dataclass, field


@dataclass(frozen=True)
class CarSetup:
    front_wing: int
    rear_wing: int
    engine: int
    brakes: int
    gear: int
    suspension: int

    def values(self) -> tuple[int, ...]:
        return (
            self.front_wing,
            self.rear_wing,
            self.engine,
            self.brakes,
            self.gear,
            self.suspension,
        )


@dataclass(frozen=True)
class SetupRange:
    low: CarSetup
    recommended: CarSetup
    high: CarSetup
    source: str
    source_version: str
    confidence: str


@dataclass(frozen=True)
class PracticeLap:
    lap_number: int
    setup: CarSetup
    lap_time_seconds: float | None
    driver_error_seconds: float
    valid: bool
    feedback: str
    source: str = "manual_practice_entry"

    @property
    def net_time_seconds(self) -> float | None:
        if self.lap_time_seconds is None or not self.valid:
            return None
        return round(self.lap_time_seconds - self.driver_error_seconds, 3)


@dataclass(frozen=True)
class SetupSession:
    profile_id: int
    season: int
    race_number: int
    track_name: str
    initial_range: SetupRange
    laps: tuple[PracticeLap, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SetupSessionResult:
    session: SetupSession
    best_lap: PracticeLap | None
    best_setup: CarSetup | None
    completed_laps: int
    remaining_laps: int
    status: str
