from dataclasses import replace

from .errors import SetupSessionError
from .models import (
    CarSetup,
    PracticeLap,
    SetupRange,
    SetupSession,
    SetupSessionResult,
)

MAX_PRACTICE_LAPS = 8
SETUP_MIN = 0
SETUP_MAX = 999


def validate_setup(setup: CarSetup) -> None:
    for value in setup.values():
        if not SETUP_MIN <= value <= SETUP_MAX:
            raise SetupSessionError(
                f"Valor de setup fora da faixa {SETUP_MIN}-{SETUP_MAX}: {value}"
            )


def build_setup_range(
    recommended: CarSetup,
    *,
    tolerance: int,
    source: str,
    source_version: str,
    confidence: str = "baixa",
) -> SetupRange:
    validate_setup(recommended)
    if tolerance < 0:
        raise SetupSessionError("tolerance nao pode ser negativa")

    def shifted(delta: int) -> CarSetup:
        values = [min(SETUP_MAX, max(SETUP_MIN, value + delta)) for value in recommended.values()]
        result = CarSetup(*values)
        validate_setup(result)
        return result

    return SetupRange(
        low=shifted(-tolerance),
        recommended=recommended,
        high=shifted(tolerance),
        source=source,
        source_version=source_version,
        confidence=confidence,
    )


def create_session(
    *,
    profile_id: int,
    season: int,
    race_number: int,
    track_name: str,
    initial_range: SetupRange,
) -> SetupSession:
    if profile_id <= 0 or season <= 0 or race_number <= 0:
        raise SetupSessionError("profile_id, season e race_number devem ser maiores que zero")
    if not track_name.strip():
        raise SetupSessionError("track_name nao pode estar vazio")
    return SetupSession(
        profile_id=profile_id,
        season=season,
        race_number=race_number,
        track_name=track_name.strip(),
        initial_range=initial_range,
    )


def add_practice_lap(session: SetupSession, lap: PracticeLap) -> SetupSession:
    if len(session.laps) >= MAX_PRACTICE_LAPS:
        raise SetupSessionError("A sessao ja possui as oito voltas de treino")
    expected_number = len(session.laps) + 1
    if lap.lap_number != expected_number:
        raise SetupSessionError(
            f"A proxima volta deve ser {expected_number}; recebido {lap.lap_number}"
        )
    validate_setup(lap.setup)
    if lap.driver_error_seconds < 0:
        raise SetupSessionError("driver_error_seconds nao pode ser negativo")
    if lap.valid and (lap.lap_time_seconds is None or lap.lap_time_seconds <= 0):
        raise SetupSessionError("Volta valida precisa de tempo maior que zero")
    if lap.lap_time_seconds is not None and lap.driver_error_seconds > lap.lap_time_seconds:
        raise SetupSessionError("Erro do piloto nao pode superar o tempo da volta")
    return replace(session, laps=session.laps + (lap,))


def evaluate_session(session: SetupSession) -> SetupSessionResult:
    candidates = [lap for lap in session.laps if lap.net_time_seconds is not None]
    best = min(candidates, key=lambda lap: lap.net_time_seconds) if candidates else None
    completed = len(session.laps)
    if completed == 0:
        status = "nao_iniciada"
    elif completed < MAX_PRACTICE_LAPS:
        status = "em_andamento"
    else:
        status = "concluida"
    return SetupSessionResult(
        session=session,
        best_lap=best,
        best_setup=best.setup if best else None,
        completed_laps=completed,
        remaining_laps=MAX_PRACTICE_LAPS - completed,
        status=status,
    )
