from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class GproApiSettings:
    base_url: str
    token: str
    timeout_seconds: float
    language: str
    raw_data_dir: Path
    next_race_path: str
    driver_path: str
    car_path: str
    weather_path: str
    race_analysis_path: str

    @classmethod
    def from_environment(cls, project_root: Path | None = None) -> "GproApiSettings":
        root = (project_root or Path(__file__).resolve().parents[3]).resolve()
        return cls(
            base_url=os.getenv("GPRO_API_BASE_URL", "https://gpro.net").rstrip("/"),
            token=os.getenv("GPRO_API_TOKEN", "").strip(),
            timeout_seconds=float(os.getenv("GPRO_API_TIMEOUT_SECONDS", "20")),
            language=os.getenv("GPRO_API_LANGUAGE", "br").strip() or "br",
            raw_data_dir=Path(
                os.getenv("GPRO_RAW_DATA_DIR", str(root / "data" / "raw_api"))
            ).expanduser().resolve(),
            next_race_path=os.getenv("GPRO_API_NEXT_RACE_PATH", "").strip(),
            driver_path=os.getenv("GPRO_API_DRIVER_PATH", "").strip(),
            car_path=os.getenv("GPRO_API_CAR_PATH", "").strip(),
            weather_path=os.getenv("GPRO_API_WEATHER_PATH", "").strip(),
            race_analysis_path=os.getenv("GPRO_API_RACE_ANALYSIS_PATH", "").strip(),
        )
