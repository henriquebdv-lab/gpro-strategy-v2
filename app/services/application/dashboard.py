from dataclasses import asdict

from app.domain.tracks import resolve_track
from app.services.gpro_api import (
    AccountSnapshotService,
    GproApiClient,
    GproApiSettings,
    NormalizedAccountSnapshotService,
)

from .catalog import load_track_catalog


def _value(field):
    return None if field is None else field.value


def build_dashboard_state(config: dict) -> dict:
    tracks, catalog_status = load_track_catalog(config["COMMUNITY_TRACKS_PATH"])
    state = {
        "api": {"available": False, "message": "API desativada ou ainda não configurada"},
        "catalog": catalog_status,
        "race": None,
        "driver": None,
        "car": None,
        "weather": None,
        "track": None,
        "sources": [],
    }
    if not config.get("GPRO_API_ENABLED"):
        return state
    try:
        settings = GproApiSettings.from_environment()
        normalized = NormalizedAccountSnapshotService(
            AccountSnapshotService(GproApiClient(settings), settings)
        ).load()
        resolution = resolve_track(str(normalized.race.track_api_name.value), tracks)
        track = resolution.track
        state.update(
            api={"available": True, "message": "Dados atuais carregados da API"},
            race={
                "season": normalized.race.season.value,
                "race_number": normalized.race.race_number.value,
                "track_name": resolution.canonical_name,
                "api_track_name": resolution.api_name,
            },
            driver={
                "name": normalized.driver.name.value,
                "attributes": [
                    ("Concentração", _value(normalized.driver.concentration)),
                    ("Talento", _value(normalized.driver.talent)),
                    ("Agressividade", _value(normalized.driver.aggressiveness)),
                    ("Experiência", _value(normalized.driver.experience)),
                    ("Conhecimento técnico", _value(normalized.driver.technical_insight)),
                    ("Resistência", _value(normalized.driver.stamina)),
                    ("Carisma", _value(normalized.driver.charisma)),
                    ("Motivação", _value(normalized.driver.motivation)),
                    ("Peso", _value(normalized.driver.weight_kg)),
                ],
            },
            car=[
                {
                    "name": item.canonical_name,
                    "level": item.level.value,
                    "wear": item.wear_pct.value,
                }
                for item in normalized.car.parts
            ],
            weather=(
                [
                    {
                        "period": item.period.upper(),
                        "temperature": _value(item.temperature_c),
                        "humidity": _value(item.humidity_pct),
                        "condition": _value(item.condition),
                        "rain": _value(item.rain_probability_pct),
                    }
                    for item in normalized.weather.periods
                ]
                if normalized.weather
                else None
            ),
            track=(
                {
                    "name": track.canonical_name,
                    "laps": _value(track.laps),
                    "lap_km": _value(track.lap_km),
                    "race_km": _value(track.race_km),
                    "pit_seconds": _value(track.pit_seconds),
                    "downforce": _value(track.downforce),
                    "overtaking": _value(track.overtaking),
                    "suspension": _value(track.suspension),
                    "fuel_category": _value(track.fuel_category),
                    "tyre_wear_category": _value(track.tyre_wear_category),
                    "source": "Modelo comunitário",
                }
                if track
                else {"name": resolution.canonical_name, "source": "Somente API"}
            ),
        )
    except Exception as exc:
        state["api"] = {"available": False, "message": str(exc)}
    return state
