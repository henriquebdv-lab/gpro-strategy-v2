from collections.abc import Iterable, Mapping
import re
from typing import Any

from .aliases import (
    DRIVER_ALIASES,
    EXPECTED_PARTS,
    FLAT_CAR_PARTS,
    PART_NAME_ALIASES,
    RACE_ALIASES,
)
from .errors import SnapshotNormalizationError
from .models import (
    CarData,
    CarPartData,
    DriverData,
    NormalizedAccountSnapshot,
    RaceIdentity,
    SourceField,
    WeatherData,
    WeatherPeriod,
)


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


def _find(mapping: Mapping[str, Any], aliases: Iterable[str], *, required: bool = False) -> SourceField | None:
    for key in aliases:
        if key in mapping and mapping[key] is not None and mapping[key] != "":
            return SourceField(value=mapping[key], original_key=key)
    if required:
        raise SnapshotNormalizationError(
            "Campo obrigatório ausente. Chaves aceitas: " + ", ".join(aliases)
        )
    return None


def _integer(field: SourceField | None, label: str) -> SourceField | None:
    if field is None:
        return None
    try:
        value = int(field.value)
    except (TypeError, ValueError) as exc:
        raise SnapshotNormalizationError(f"{label} deve ser inteiro; recebido {field.value!r}") from exc
    return SourceField(value=value, original_key=field.original_key)


def _number(field: SourceField | None, label: str) -> SourceField | None:
    if field is None:
        return None
    raw = str(field.value).strip().replace("%", "").replace(",", ".")
    try:
        value = float(raw)
    except ValueError as exc:
        raise SnapshotNormalizationError(f"{label} deve ser numérico; recebido {field.value!r}") from exc
    if value.is_integer():
        value = int(value)
    return SourceField(value=value, original_key=field.original_key)


def _normalized_name(value: Any) -> str:
    text = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")
    return PART_NAME_ALIASES.get(text, text)


def normalize_race(payload: Any) -> RaceIdentity:
    data = _unwrap(payload)
    if not isinstance(data, Mapping):
        raise SnapshotNormalizationError("Resposta de próxima corrida deve ser um objeto JSON")
    track = _find(data, RACE_ALIASES["track_api_name"], required=True)
    return RaceIdentity(
        track_api_name=track,
        season=_integer(_find(data, RACE_ALIASES["season"]), "season"),
        race_number=_integer(_find(data, RACE_ALIASES["race_number"]), "race_number"),
        track_id=_integer(_find(data, RACE_ALIASES["track_id"]), "track_id"),
    )


def normalize_driver(payload: Any) -> DriverData:
    data = _unwrap(payload)
    if not isinstance(data, Mapping):
        raise SnapshotNormalizationError("Resposta de piloto deve ser um objeto JSON")
    values = {
        name: _find(data, aliases, required=name == "name")
        for name, aliases in DRIVER_ALIASES.items()
    }
    for name in tuple(values):
        if name != "name":
            values[name] = _number(values[name], name)
    return DriverData(**values)


def _parts_collection(data: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    for key in ("parts", "carParts", "car_parts", "pecas"):
        value = data.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, Mapping)]
        if isinstance(value, Mapping):
            return [
                {"name": name, **details}
                for name, details in value.items()
                if isinstance(details, Mapping)
            ]
    return []


def _normalize_flat_car(data: Mapping[str, Any]) -> list[CarPartData]:
    parts: list[CarPartData] = []
    for canonical, (api_label, level_key, wear_key) in FLAT_CAR_PARTS.items():
        level = _integer(_find(data, (level_key,), required=True), f"nível de {api_label}")
        wear = _number(_find(data, (wear_key,), required=True), f"desgaste de {api_label}")
        if not 0 <= float(wear.value) <= 100:
            raise SnapshotNormalizationError(
                f"Desgaste atual de {api_label} fora de 0-100: {wear.value}"
            )
        parts.append(
            CarPartData(
                canonical_name=canonical,
                api_name=SourceField(api_label, original_key=level_key),
                level=level,
                wear_pct=wear,
            )
        )
    return parts


def normalize_car(payload: Any, *, require_all_parts: bool = True) -> CarData:
    data = _unwrap(payload)
    if not isinstance(data, Mapping):
        raise SnapshotNormalizationError("Resposta de carro deve ser um objeto JSON")

    if all(level_key in data and wear_key in data for _, level_key, wear_key in FLAT_CAR_PARTS.values()):
        return CarData(parts=tuple(_normalize_flat_car(data)))

    parts = []
    for item in _parts_collection(data):
        api_name = _find(item, ("name", "partName", "part_name", "piece", "peca"), required=True)
        canonical = _normalized_name(api_name.value)
        level = _integer(_find(item, ("level", "lvl", "nivel"), required=True), f"nível de {api_name.value}")
        wear = _number(
            _find(item, ("wear", "wearPct", "wear_pct", "wearPercentage", "desgaste"), required=True),
            f"desgaste de {api_name.value}",
        )
        if not 0 <= float(wear.value) <= 100:
            raise SnapshotNormalizationError(
                f"Desgaste atual de {api_name.value} fora de 0-100: {wear.value}"
            )
        parts.append(CarPartData(canonical, api_name, level, wear))

    found = {part.canonical_name for part in parts}
    missing = [name for name in EXPECTED_PARTS if name not in found]
    if require_all_parts and missing:
        raise SnapshotNormalizationError(
            "Resposta do carro não contém as 11 peças esperadas. Ausentes: "
            + ", ".join(missing)
        )
    return CarData(parts=tuple(parts))


def normalize_weather(payload: Any) -> WeatherData:
    data = _unwrap(payload)
    if not isinstance(data, Mapping):
        raise SnapshotNormalizationError("Resposta de clima deve ser um objeto JSON")
    periods = []
    keys = (
        ("q1", ("q1", "qualifying1", "qualifying_1")),
        ("q2", ("q2", "qualifying2", "qualifying_2")),
        ("race", ("race", "corrida")),
    )
    for period_name, aliases in keys:
        block = next((data[key] for key in aliases if isinstance(data.get(key), Mapping)), None)
        if block is None:
            continue
        periods.append(
            WeatherPeriod(
                period=period_name,
                temperature_c=_number(_find(block, ("temperature", "temperatureC", "temp", "temperatura")), "temperature"),
                humidity_pct=_number(_find(block, ("humidity", "humidityPct", "umidade")), "humidity"),
                condition=_find(block, ("condition", "weather", "clima")),
                rain_probability_pct=_number(
                    _find(block, ("rainProbability", "rain_probability", "rainPct", "chanceRain")),
                    "rain_probability",
                ),
            )
        )
    if not periods:
        raise SnapshotNormalizationError("Nenhum bloco de clima Q1, Q2 ou corrida foi reconhecido")
    return WeatherData(periods=tuple(periods))


def normalize_account_snapshot(snapshot: Any) -> NormalizedAccountSnapshot:
    weather = None
    if snapshot.weather is not None:
        try:
            weather = normalize_weather(snapshot.weather.payload)
        except SnapshotNormalizationError:
            weather = None
    return NormalizedAccountSnapshot(
        race=normalize_race(snapshot.next_race.payload),
        driver=normalize_driver(snapshot.driver.payload),
        car=normalize_car(snapshot.car.payload),
        weather=weather,
    )
