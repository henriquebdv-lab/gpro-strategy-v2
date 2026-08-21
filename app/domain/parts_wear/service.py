from collections.abc import Mapping

from app.domain.tracks.models import CommunityTrack

from .errors import PartsWearProjectionError
from .models import CarPartState, PartWearProjection, PartsWearProjectionResult

EXPECTED_PARTS = (
    "chassis",
    "engine",
    "front_wing",
    "rear_wing",
    "underbody",
    "sidepods",
    "cooling",
    "gearbox",
    "brakes",
    "suspension",
    "electronics",
)


def _status(wear_after_pct: float) -> str:
    if wear_after_pct >= 100:
        return "quebra_projetada"
    if wear_after_pct >= 90:
        return "critico"
    if wear_after_pct >= 80:
        return "atencao"
    return "abaixo_80"


def project_parts_wear(
    *,
    profile_id: int,
    season: int,
    race_number: int,
    track: CommunityTrack,
    current_parts: tuple[CarPartState, ...],
    adjustment_factors: Mapping[str, float] | None = None,
    adjustment_descriptions: Mapping[str, str] | None = None,
) -> PartsWearProjectionResult:
    if profile_id <= 0 or season <= 0 or race_number <= 0:
        raise PartsWearProjectionError("profile_id, season e race_number devem ser maiores que zero")
    states = {part.canonical_name: part for part in current_parts}
    missing_states = [name for name in EXPECTED_PARTS if name not in states]
    missing_base = [name for name in EXPECTED_PARTS if name not in track.parts_wear]
    if missing_states:
        raise PartsWearProjectionError("Estado atual ausente para: " + ", ".join(missing_states))
    if missing_base:
        raise PartsWearProjectionError("Desgaste-base comunitario ausente para: " + ", ".join(missing_base))

    factors = adjustment_factors or {}
    descriptions = adjustment_descriptions or {}
    projections = []
    confidence_values = []
    for name in EXPECTED_PARTS:
        state = states[name]
        if state.level <= 0:
            raise PartsWearProjectionError(f"Nivel invalido para {name}: {state.level}")
        if not 0 <= state.wear_before_pct <= 100:
            raise PartsWearProjectionError(
                f"Desgaste atual de {name} fora de 0-100: {state.wear_before_pct}"
            )
        factor = float(factors.get(name, 1.0))
        if factor <= 0:
            raise PartsWearProjectionError(f"Fator de ajuste de {name} deve ser maior que zero")
        base = track.parts_wear[name]
        increment = round(float(base.value) * factor, 2)
        after = round(state.wear_before_pct + increment, 2)
        confidence = "media" if factor == 1.0 else "baixa"
        confidence_values.append(confidence)
        projections.append(
            PartWearProjection(
                canonical_name=name,
                level=state.level,
                wear_before_pct=round(state.wear_before_pct, 2),
                projected_increment_pct=increment,
                wear_after_pct=after,
                threshold_status=_status(after),
                source=base.source,
                source_version=base.source_version,
                confidence=confidence,
                adjustment_factor=factor,
                adjustment_description=descriptions.get(
                    name,
                    "Sem ajuste pessoal; aplicado somente o desgaste-base da pista"
                    if factor == 1.0
                    else "Fator informado externamente; origem deve ser persistida pelo chamador",
                ),
            )
        )
    overall = "baixa" if "baixa" in confidence_values else "media"
    return PartsWearProjectionResult(
        profile_id=profile_id,
        season=season,
        race_number=race_number,
        track_name=track.canonical_name,
        projections=tuple(projections),
        source_summary="Desgaste-base da pista importado do modelo comunitario versionado",
        confidence=overall,
    )
