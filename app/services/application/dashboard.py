from app.domain.account_snapshot import (
    normalize_car,
    normalize_driver,
    normalize_race,
    normalize_weather,
)
from app.domain.tracks import resolve_track
from app.services.gpro_api import AccountSnapshotService, GproApiClient, GproApiSettings

from .catalog import load_track_catalog


TRACK_ALIASES = {
    "zandvoortgp": "Zandvoort",
    "indianapolisoval": "Indianapolis Oval",
    "bakucitycircuit": "Baku City",
}


def _value(field):
    return None if field is None else field.value


DASHBOARD_BUILD = "v2-api-real-consolidado-02"

def _empty_state(catalog_status):
    return {
        "api": {
            "available": False,
            "message": "API desativada ou ainda não configurada",
        },
        "catalog": catalog_status,
        "race": None,
        "driver": None,
        "car": None,
        "weather": None,
        "track": None,
        "sources": [f"Painel: {DASHBOARD_BUILD}"],
    }



def build_dashboard_state(config: dict) -> dict:
    tracks, catalog_status = load_track_catalog(config["COMMUNITY_TRACKS_PATH"])
    state = _empty_state(catalog_status)

    if not config.get("GPRO_API_ENABLED"):
        return state

    try:
        settings = GproApiSettings.from_environment()
        raw = AccountSnapshotService(GproApiClient(settings), settings).load()

        # Cada resposta é normalizada separadamente. Um clima ainda não mapeado
        # não pode impedir pista, piloto e carro de aparecerem.
        race = normalize_race(raw.next_race.payload)
        driver = normalize_driver(raw.driver.payload)
        car = normalize_car(raw.car.payload)

        weather = None
        weather_message = "Clima ainda não mapeado no endpoint Practice"
        if raw.weather is not None:
            try:
                weather = normalize_weather(raw.weather.payload)
                weather_message = "Clima carregado da API"
            except Exception:
                weather = None

        resolution = resolve_track(
            str(race.track_api_name.value),
            tracks,
            aliases=TRACK_ALIASES,
        )
        track = resolution.track

        state.update(
            api={
                "available": True,
                "message": "Pista, piloto e carro carregados da API",
            },
            race={
                "season": _value(race.season),
                "race_number": _value(race.race_number),
                "track_name": resolution.canonical_name,
                "api_track_name": resolution.api_name,
            },
            driver={
                "name": driver.name.value,
                "attributes": [
                    ("Concentração", _value(driver.concentration)),
                    ("Talento", _value(driver.talent)),
                    ("Agressividade", _value(driver.aggressiveness)),
                    ("Experiência", _value(driver.experience)),
                    ("Conhecimento técnico", _value(driver.technical_insight)),
                    ("Resistência", _value(driver.stamina)),
                    ("Carisma", _value(driver.charisma)),
                    ("Motivação", _value(driver.motivation)),
                    ("Peso", _value(driver.weight_kg)),
                ],
            },
            car=[
                {
                    "name": item.canonical_name,
                    "level": item.level.value,
                    "wear": item.wear_pct.value,
                }
                for item in car.parts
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
                    for item in weather.periods
                ]
                if weather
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
                else {
                    "name": resolution.canonical_name,
                    "source": "Somente API",
                }
            ),
            sources=[
                "API GPRO: TrackProfile, DriProfile e UpdateCar",
                f"Catálogo: {catalog_status.get('message', 'indisponível')}",
                weather_message,
            ],
        )
    except Exception as exc:
        state["api"] = {
            "available": False,
            "message": f"Falha ao normalizar dados principais: {exc}",
        }

    return state
