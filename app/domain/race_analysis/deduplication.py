from collections.abc import Iterable

from .errors import DuplicateRaceAnalysisError
from .models import RaceAnalysisData


def ensure_not_duplicate(
    candidate: RaceAnalysisData,
    existing: Iterable[RaceAnalysisData],
) -> None:
    for item in existing:
        same_identity = (
            item.profile_id == candidate.profile_id
            and item.season == candidate.season
            and item.race_number == candidate.race_number
        )
        if same_identity and item.raw_sha256 == candidate.raw_sha256:
            raise DuplicateRaceAnalysisError(
                f"Race Analysis duplicado para profile_id={candidate.profile_id}, "
                f"temporada={candidate.season}, corrida={candidate.race_number}"
            )
        if same_identity and item.raw_sha256 != candidate.raw_sha256:
            raise DuplicateRaceAnalysisError(
                "Ja existe Race Analysis para o mesmo perfil, temporada e corrida com "
                "conteudo diferente; reprocessamento deve ser explicito"
            )
