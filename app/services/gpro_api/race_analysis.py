from app.domain.race_analysis import RaceAnalysisData, parse_race_analysis

from .client import GproApiClient
from .errors import GproApiConfigurationError
from .settings import GproApiSettings


class RaceAnalysisImportService:
    def __init__(self, client: GproApiClient, settings: GproApiSettings):
        self.client = client
        self.settings = settings

    def load(
        self,
        *,
        profile_id: int,
        expected_season: int,
        expected_race_number: int,
    ) -> RaceAnalysisData:
        if not self.settings.race_analysis_path:
            raise GproApiConfigurationError(
                "GPRO_API_RACE_ANALYSIS_PATH ainda nao foi configurado"
            )
        result = self.client.get(
            "race_analysis",
            self.settings.race_analysis_path,
            query={"season": expected_season, "race": expected_race_number},
        )
        return parse_race_analysis(
            result.payload,
            profile_id=profile_id,
            expected_season=expected_season,
            expected_race_number=expected_race_number,
            raw_sha256=result.archived.sha256,
            raw_json_path=str(result.archived.path),
        )
