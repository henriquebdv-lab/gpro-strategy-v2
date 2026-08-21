from collections.abc import Mapping
from typing import Any

from .errors import RaceAnalysisError, RaceIdentityMismatchError
from .fuel_units import convert_fuel_value
from .models import RaceAnalysisData, RaceStint


def _unwrap(payload: Any) -> Any:
    current = payload
    for _ in range(3):
        if not isinstance(current, Mapping):
            return current
        for key in ("data", "result", "response", "payload"):
            value = current.get(key)
            if isinstance(value, (Mapping, list)):
                current = value
                break
        else:
            return current
    return current


def _first(data: Mapping[str, Any], *keys: str, required: bool = False) -> Any:
    for key in keys:
        if key in data and data[key] is not None and data[key] != "":
            return data[key]
    if required:
        raise RaceAnalysisError("Campo obrigatorio ausente: " + ", ".join(keys))
    return None


def _integer(value: Any, label: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise RaceAnalysisError(f"{label} deve ser inteiro; recebido {value!r}") from exc


def _float_or_none(value: Any, label: str) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(str(value).replace("%", "").replace(",", "."))
    except ValueError as exc:
        raise RaceAnalysisError(f"{label} deve ser numerico; recebido {value!r}") from exc


def _fuel(block: Mapping[str, Any], field: str, aliases: tuple[str, ...], unit_aliases: tuple[str, ...]):
    value = _first(block, *aliases)
    if value is None:
        return None
    unit = _first(block, *unit_aliases)
    return convert_fuel_value(field, value, unit)


def parse_race_analysis(
    payload: Any,
    *,
    profile_id: int,
    expected_season: int,
    expected_race_number: int,
    raw_sha256: str,
    raw_json_path: str,
) -> RaceAnalysisData:
    data = _unwrap(payload)
    if not isinstance(data, Mapping):
        raise RaceAnalysisError("Race Analysis deve ser um objeto JSON")

    season = _integer(_first(data, "season", "seasonNumber", "temporada", required=True), "season")
    race_number = _integer(
        _first(data, "race", "raceNumber", "race_number", "corrida", required=True),
        "race_number",
    )
    track_name = str(
        _first(data, "track", "trackName", "track_name", "pista", required=True)
    ).strip()

    if season != expected_season or race_number != expected_race_number:
        raise RaceIdentityMismatchError(
            f"Race Analysis S{season} R{race_number} nao corresponde ao esperado "
            f"S{expected_season} R{expected_race_number}"
        )
    if profile_id <= 0:
        raise RaceAnalysisError("profile_id deve ser maior que zero")

    raw_stints = _first(data, "stints", "raceStints", "race_stints", "trechos", required=True)
    if not isinstance(raw_stints, list) or not raw_stints:
        raise RaceAnalysisError("Race Analysis nao contem lista de stints")

    stints = []
    for index, item in enumerate(raw_stints, start=1):
        if not isinstance(item, Mapping):
            raise RaceAnalysisError(f"Stint {index} deve ser um objeto JSON")
        number = _integer(_first(item, "stint", "stintNumber", "number") or index, "stint_number")
        tyre_left = _float_or_none(
            _first(item, "tyreLeft", "tyre_left", "tyreRemaining", "pneuRestante"),
            "tyre_left_pct",
        )
        if tyre_left is not None and not 0 <= tyre_left <= 100:
            raise RaceAnalysisError(f"Pneu restante fora de 0-100 no stint {number}")

        stints.append(
            RaceStint(
                stint_number=number,
                start_lap=_integer(_first(item, "startLap", "start_lap") or 0, "start_lap") or None,
                end_lap=_integer(_first(item, "endLap", "end_lap", "pitLap", "pit_lap") or 0, "end_lap") or None,
                start_fuel=_fuel(
                    item,
                    "startFuel",
                    ("startFuel", "start_fuel"),
                    ("startFuelUnit", "start_fuel_unit"),
                ),
                fuel_left=_fuel(
                    item,
                    "fuelLeft",
                    ("fuelLeft", "fuel_left"),
                    ("fuelLeftUnit", "fuel_left_unit"),
                ),
                refilled_to=_fuel(
                    item,
                    "refilledTo",
                    ("refilledTo", "refilled_to"),
                    ("refilledToUnit", "refilled_to_unit"),
                ),
                finish_fuel=_fuel(
                    item,
                    "finishFuel",
                    ("finishFuel", "finish_fuel"),
                    ("finishFuelUnit", "finish_fuel_unit"),
                ),
                tyre_left_pct=tyre_left,
                compound=_first(item, "compound", "tyre", "pneu"),
            )
        )

    return RaceAnalysisData(
        profile_id=profile_id,
        season=season,
        race_number=race_number,
        track_name=track_name,
        raw_sha256=raw_sha256,
        raw_json_path=raw_json_path,
        stints=tuple(stints),
        original_payload=payload,
    )
