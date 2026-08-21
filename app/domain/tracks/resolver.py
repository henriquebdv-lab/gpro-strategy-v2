import re
import unicodedata
from collections.abc import Iterable, Mapping

from .errors import AmbiguousTrackMatchError
from .models import CommunityTrack, TrackResolution


def normalize_track_name(name: str) -> str:
    decomposed = unicodedata.normalize("NFKD", name)
    ascii_name = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "", ascii_name.lower())


def resolve_track(
    api_name: str,
    tracks: Iterable[CommunityTrack],
    aliases: Mapping[str, str] | None = None,
) -> TrackResolution:
    clean_api = api_name.strip()
    if not clean_api:
        raise ValueError("Nome da pista recebido da API esta vazio")
    normalized_api = normalize_track_name(clean_api)
    alias_target = (aliases or {}).get(normalized_api)
    target = normalize_track_name(alias_target) if alias_target else normalized_api

    matches = [track for track in tracks if normalize_track_name(track.canonical_name) == target]
    if len(matches) > 1:
        raise AmbiguousTrackMatchError(f"Mais de uma pista corresponde a {api_name!r}")
    if not matches:
        return TrackResolution(
            api_name=clean_api,
            canonical_name=clean_api,
            matched_by="api_only",
            track=None,
            missing_from_community_model=True,
        )
    track = matches[0]
    return TrackResolution(
        api_name=clean_api,
        canonical_name=track.canonical_name,
        matched_by="alias" if alias_target else "normalized_name",
        track=track,
        missing_from_community_model=False,
    )
