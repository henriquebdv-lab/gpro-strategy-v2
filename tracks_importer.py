from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Iterable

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

TEXT_FIELDS = {
    "downforce",
    "overtaking",
    "suspension",
    "fuel_category",
    "tyre_wear_category",
    "grip",
}
INTEGER_FIELDS = {"laps", "power", "handling", "acceleration", "corners"}
MAX_HEADER_SCAN_ROWS = 100
MAX_EMPTY_ROWS_AFTER_DATA = 20


def _clean_header(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())


def _row_values(row: Iterable[Any]) -> list[Any]:
    return [cell.value if hasattr(cell, "value") else cell for cell in row]


def _find_header(ws) -> tuple[int, dict[str, int]]:
    """Localiza o cabeçalho sem depender de ws.max_row/ws.max_column.

    Algumas planilhas geradas por aplicações externas não gravam a dimensão da
    worksheet. Nesse caso, openpyxl pode retornar max_row=None em modo read_only.
    A leitura sequencial continua válida e é usada aqui.
    """
    for row_index, row in enumerate(ws.iter_rows(), start=1):
        if row_index > MAX_HEADER_SCAN_ROWS:
            break
        values = _row_values(row)
        headers = {
            _clean_header(value): column
            for column, value in enumerate(values, start=1)
            if _clean_header(value)
        }
        has_name = any(name in headers for name in COLUMN_ALIASES["name"])
        has_laps = any(name in headers for name in COLUMN_ALIASES["laps"])
        has_lap_length = any(name in headers for name in COLUMN_ALIASES["lap_km"])
        if has_name and has_laps and has_lap_length:
            return row_index, headers
    raise TrackImportError(
        "Cabeçalho da tabela Tracks não foi localizado nas primeiras "
        f"{MAX_HEADER_SCAN_ROWS} linhas"
    )


def _col(headers: dict[str, int], aliases: tuple[str, ...]) -> int | None:
    return next((headers[name] for name in aliases if name in headers), None)


def _cell(values: list[Any], column: int | None) -> Any:
    if column is None or column < 1 or column > len(values):
        return None
    return values[column - 1]


def _number(value: Any, field: str) -> int | float | None:
    if value is None or value == "":
        return None
    try:
        number = float(str(value).strip().replace(",", "."))
    except ValueError as exc:
        raise TrackImportError(f"Valor numérico inválido em {field}: {value!r}") from exc
    return int(number) if field in INTEGER_FIELDS and number.is_integer() else number


def _value(values: list[Any], headers: dict[str, int], field: str):
    raw = _cell(values, _col(headers, COLUMN_ALIASES[field]))
    if raw is None or raw == "":
        return None
    if field in TEXT_FIELDS:
        return str(raw).strip()
    return _number(raw, field)


def _field(value: Any, version: str) -> TrackField | None:
    if value is None:
        return None
    return TrackField(
        value=value,
        source="community_spreadsheet",
        source_version=version,
    )


def import_tracks(workbook_path: Path, *, source_version: str) -> list[CommunityTrack]:
    workbook_path = Path(workbook_path)
    if not workbook_path.is_file():
        raise TrackImportError(f"Planilha não encontrada: {workbook_path}")

    workbook = load_workbook(
        workbook_path,
        read_only=True,
        data_only=True,
    )
    try:
        if "Tracks" not in workbook.sheetnames:
            raise TrackImportError("A planilha não possui a aba Tracks")

        ws = workbook["Tracks"]
        header_row, headers = _find_header(ws)
        name_col = _col(headers, COLUMN_ALIASES["name"])
        if name_col is None:
            raise TrackImportError("Coluna de nome da pista não localizada")

        tracks: list[CommunityTrack] = []
        empty_rows = 0
        for row_index, row in enumerate(
            ws.iter_rows(min_row=header_row + 1),
            start=header_row + 1,
        ):
            values = _row_values(row)
            raw_name = _cell(values, name_col)

            if raw_name is None or not str(raw_name).strip():
                empty_rows += 1
                if tracks and empty_rows >= MAX_EMPTY_ROWS_AFTER_DATA:
                    break
                continue

            empty_rows = 0
            canonical_name = str(raw_name).strip()
            kwargs = {
                field: _field(_value(values, headers, field), source_version)
                for field in COLUMN_ALIASES
                if field != "name"
            }
            parts = {}
            for header, canonical in PART_COLUMNS.items():
                column = headers.get(header)
                value = _number(_cell(values, column), canonical)
                if value is not None:
                    parts[canonical] = _field(value, source_version)

            tracks.append(
                CommunityTrack(
                    canonical_name=canonical_name,
                    parts_wear=parts,
                    **kwargs,
                )
            )

        if not tracks:
            raise TrackImportError("Nenhuma pista válida foi encontrada na aba Tracks")

        normalized_names = [track.canonical_name.casefold() for track in tracks]
        if len(normalized_names) != len(set(normalized_names)):
            duplicates = sorted(
                {
                    name
                    for name in normalized_names
                    if normalized_names.count(name) > 1
                }
            )
            raise TrackImportError(
                "A aba Tracks contém nomes de pista duplicados: "
                + ", ".join(duplicates)
            )
        return tracks
    finally:
        workbook.close()


def export_versioned_catalog(
    workbook_path: Path,
    output_path: Path,
    *,
    source_version: str,
) -> dict[str, Any]:
    workbook_path = Path(workbook_path)
    output_path = Path(output_path)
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
    output_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return document
