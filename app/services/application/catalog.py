from dataclasses import fields
import json
from pathlib import Path

from app.domain.tracks import CommunityTrack, TrackField


def _field(value):
    if value is None:
        return None
    return TrackField(**value)


def load_track_catalog(path: str | Path) -> tuple[list[CommunityTrack], dict]:
    target = Path(path)
    if not target.is_file():
        return [], {"available": False, "message": "Catálogo comunitário ainda não importado"}
    document = json.loads(target.read_text(encoding="utf-8"))
    tracks = []
    field_names = {item.name for item in fields(CommunityTrack)}
    for raw in document.get("tracks", []):
        kwargs = {"canonical_name": raw["canonical_name"], "api_name": raw.get("api_name")}
        for name in field_names - {"canonical_name", "api_name", "parts_wear"}:
            kwargs[name] = _field(raw.get(name))
        kwargs["parts_wear"] = {name: _field(value) for name, value in raw.get("parts_wear", {}).items()}
        tracks.append(CommunityTrack(**kwargs))
    return tracks, {
        "available": True,
        "message": f"{len(tracks)} pistas carregadas",
        "source_version": document.get("source_version"),
        "source_sha256": document.get("source_sha256"),
    }
