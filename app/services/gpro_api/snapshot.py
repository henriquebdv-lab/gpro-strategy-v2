from dataclasses import dataclass
from typing import Any

from .client import GproApiClient, GproApiResult
from .errors import GproApiConfigurationError
from .settings import GproApiSettings


@dataclass(frozen=True)
class AccountSnapshot:
    next_race: GproApiResult
    driver: GproApiResult
    car: GproApiResult
    weather: GproApiResult | None


class AccountSnapshotService:
    def __init__(self, client: GproApiClient, settings: GproApiSettings):
        self.client = client
        self.settings = settings

    def load(self) -> AccountSnapshot:
        required = {
            "proxima_corrida": self.settings.next_race_path,
            "piloto": self.settings.driver_path,
            "carro": self.settings.car_path,
        }
        missing = [name for name, path in required.items() if not path]
        if missing:
            raise GproApiConfigurationError(
                "Endpoints obrigatorios ainda nao configurados: " + ", ".join(missing)
            )

        next_race = self.client.get("next_race", self.settings.next_race_path)
        driver = self.client.get("driver", self.settings.driver_path)
        car = self.client.get("car", self.settings.car_path)
        weather = (
            self.client.get("weather", self.settings.weather_path)
            if self.settings.weather_path
            else None
        )
        return AccountSnapshot(
            next_race=next_race,
            driver=driver,
            car=car,
            weather=weather,
        )
