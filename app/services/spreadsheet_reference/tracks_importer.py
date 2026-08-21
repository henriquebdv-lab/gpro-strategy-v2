from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from openpyxl import load_workbook

from app.domain.tracks import CommunityTrack, TrackField, TrackImportError

PART_COLUMNS = {
    "Cha": "chassis",
    "Eng": "engine",
    "FW": "front_wing",
    "RW": "rear_wing",
    "UndB": "underbody",
    "SidP": "sidepods",
    "Coo": "cooling",
    "GeaB": "gearbox",
    "Bra": "brakes",
    "Sus": "suspension",
    "Ele": "electronics",
}

COLUMN_ALIASES = {
    "name": ("Name", "Track", "Track Name", "Pista"),
    "downforce": ("Downforce",),
    "overtaking": ("Overtaking",),
    "suspension": ("Suspension",),
    "fuel_category": ("Fuel", "Fuel (5)"),
    "tyre_wear_category": ("Tyre Wear",),
    "lap_km": ("Lap Length",),
    "laps": ("Laps",),
    "race_km": ("Distance",),
    "power": ("P", "P (10)"),
    "handling": ("H",),
    "acceleration": ("A",),
    "average_speed_kmh": ("Avg. Speed", "Avg Speed"),
    "corners": ("Corners", "Corners (15)"),
    "pit_seconds": ("Pit I/O", "Pit", "Pit Time"),
    "grip": ("Grip",),
    "base_wings": ("Wings", "Wings (19)"),
    "base_engine": ("Engine",),
    "base_brakes": ("Brakes",),
    "base_gear": ("Gear",),
    "base_suspension": ("Suspension Setup", "Suspension WS", "WS (25)"),
    "base_fuel_l_per_km": ("L/km", "L/km (27)"),
    "wet_fuel_l_per_km": ("L/km (wet)",),
    "base_tyre_wear": ("Wear", "Wear (30)"),
}

TEXT_FIELDS = {"downforce", "overtaking", "suspension", "fuel_category", "tyre_wear_category", "grip"}
INTEGER_FIELDS = {"laps", "power", "handling", "acceleration", "corners"}


def _clean_header(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())


def _find_header_row(ws) -> tuple[int, dict[str, int]]:
    for row_index in range(1, min(ws.max_row, 30) + 1):
        headers = {_clean_header(ws.cell(row_index, col).value): col for col in range(1, ws.max_column + 1)}
        if any(name in headers for name in COLUMN_ALIASES["name"]) and "Laps" in headers:
            return row_index, headers
    raise TrackImportError("Cabecalho da tabela Tracks nao foi localizado")


def _col(headers: dict[str, int], aliases: tuple[str, ...]) -> int | None:
    return next((headers[name] for name in aliases if name in headers), None)


def _number(value: Any, field: str) -> int | float | None:
    if value is None or value == "":
        return None
    try:
        number = float(str(value).replace(",", "."))
    except ValueError as exc:
        raise TrackImportError(f"Valor numerico invalido em {field}: {value!r}") from exc
    return int(number) if field in INTEGER_FIELDS and number.is_integer() else number


def _value(ws, row: int, headers: dict[str, int], field: str):
    column = _col(headers, COLUMN_ALIASES[field])
    if column is None:
        return None
    raw = ws.cell(row, column).value
    if raw is None or raw == "":
        return None
    if field in TEXT_FIELDS:
        return str(raw).strip()
    return _number(raw, field)


def _field(value: Any, version: str) -> TrackField | None:
    return None if value is None else TrackField(value=value, source="community_spreadsheet", source_version=version)


def import_tracks(workbook_path: Path, *, source_version: str) -> list[CommunityTrack]:
    if not workbook_path.is_file():
        raise TrackImportError(f"Planilha nao encontrada: {workbook_path}")
    workbook = load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if "Tracks" not in workbook.sheetnames:
            raise TrackImportError("A planilha nao possui a aba Tracks")
        ws = workbook["Tracks"]
        header_row, headers = _find_header_row(ws)
        name_col = _col(headers, COLUMN_ALIASES["name"])
        tracks = []
        for row in range(header_row + 1, ws.max_row + 1):
            name = ws.cell(row, name_col).value
            if name is None or not str(name).strip():
                continue
            canonical_name = str(name).strip()
            kwargs = {
                field: _field(_value(ws, row, headers, field), source_version)
                for field in COLUMN_ALIASES
                if field != "name"
            }
            parts = {}
            for header, canonical in PART_COLUMNS.items():
                column = headers.get(header)
                if column is not None:
                    value = _number(ws.cell(row, column).value, canonical)
                    if value is not None:
                        parts[canonical] = _field(value, source_version)
            tracks.append(CommunityTrack(canonical_name=canonical_name, parts_wear=parts, **kwargs))
        if not tracks:
            raise TrackImportError("Nenhuma pista valida foi encontrada na aba Tracks")
        names = [track.canonical_name.casefold() for track in tracks]
        if len(names) != len(set(names)):
            raise TrackImportError("A aba Tracks contem nomes de pista duplicados")
        return tracks
    finally:
        workbook.close()


def export_versioned_catalog(
    workbook_path: Path,
    output_path: Path,
    *,
    source_version: str,
) -> dict[str, Any]:
    source_sha256 = hashlib.sha256(workbook_path.read_bytes()).hexdigest()
    tracks = import_tracks(workbook_path, source_version=source_version)
    document = {
        "source_name": "community_spreadsheet",
        "source_file": workbook_path.name,
        "source_version": source_version,
        "source_sha256": source_sha256,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "track_count": len(tracks),
        "tracks": [asdict(track) for track in tracks],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    return document
