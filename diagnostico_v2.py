"""Diagnóstico local da GPRO Strategy App V2.

Não exibe o token. Não altera banco, .env, planilha ou código.
Execute na raiz do projeto com o ambiente virtual ativo:
    python diagnostico_v2.py
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"
CATALOG_PATH = ROOT / "data" / "community_model" / "tracks.json"
DB_PATH = ROOT / "instance" / "gpro_v2.db"
WORKBOOK_PATH = ROOT / "doc" / "PLANILHA - TEMPORADA #112 09_Agosto_2026.xlsx"

REQUIRED_ENDPOINTS = (
    "GPRO_API_NEXT_RACE_PATH",
    "GPRO_API_DRIVER_PATH",
    "GPRO_API_CAR_PATH",
)
OPTIONAL_ENDPOINTS = (
    "GPRO_API_WEATHER_PATH",
    "GPRO_API_RACE_ANALYSIS_PATH",
)


def load_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def yes_no(value: bool) -> str:
    return "OK" if value else "PENDENTE"


def print_item(label: str, status: bool, detail: str) -> None:
    print(f"[{yes_no(status):8}] {label}: {detail}")


def catalog_diagnostic() -> tuple[bool, str]:
    if not CATALOG_PATH.is_file():
        return False, f"arquivo ausente: {CATALOG_PATH.relative_to(ROOT)}"
    if CATALOG_PATH.stat().st_size == 0:
        return False, "arquivo existe, mas está vazio"
    try:
        document = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"JSON inválido: {exc}"
    tracks = document.get("tracks")
    count = document.get("track_count")
    if not isinstance(tracks, list) or not tracks:
        return False, "JSON não contém pistas"
    if count != len(tracks):
        return False, f"track_count={count}, mas lista contém {len(tracks)}"
    first_names = ", ".join(str(item.get("canonical_name", "?")) for item in tracks[:3])
    return True, f"{len(tracks)} pistas; primeiras: {first_names}"


def database_diagnostic() -> tuple[bool, str]:
    if not DB_PATH.is_file():
        return False, f"banco ausente: {DB_PATH.relative_to(ROOT)}"
    try:
        connection = sqlite3.connect(DB_PATH)
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        profile_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(profiles)")
        } if "profiles" in tables else set()
        connection.close()
    except Exception as exc:
        return False, f"erro ao abrir SQLite: {exc}"
    required_tables = {
        "profiles", "tracks", "races", "measurements",
        "community_model_versions", "predictions",
    }
    missing = sorted(required_tables - tables)
    if integrity != "ok":
        return False, f"integrity_check={integrity}"
    if missing:
        return False, "tabelas ausentes: " + ", ".join(missing)
    if "token_env_name" not in profile_columns:
        return False, "coluna profiles.token_env_name ausente"
    return True, "estrutura consolidada presente"


def main() -> int:
    env = load_env_file(ENV_PATH)
    print("GPRO STRATEGY V2 - DIAGNÓSTICO")
    print("=" * 52)

    print_item("Raiz do projeto", ROOT.is_dir(), str(ROOT))
    print_item("Arquivo .env", ENV_PATH.is_file(), str(ENV_PATH.relative_to(ROOT)))
    print_item("Planilha original", WORKBOOK_PATH.is_file(), str(WORKBOOK_PATH.relative_to(ROOT)))

    openpyxl_ok = importlib.util.find_spec("openpyxl") is not None
    print_item("Dependência openpyxl", openpyxl_ok, "instalada" if openpyxl_ok else "execute pip install -e \".[dev]\"")

    catalog_ok, catalog_detail = catalog_diagnostic()
    print_item("Catálogo comunitário", catalog_ok, catalog_detail)

    db_ok, db_detail = database_diagnostic()
    print_item("Banco SQLite", db_ok, db_detail)

    enabled = env.get("GPRO_API_ENABLED", "false").lower() == "true"
    token_present = bool(env.get("GPRO_API_TOKEN", ""))
    base_url = env.get("GPRO_API_BASE_URL", "")
    print_item("API habilitada", enabled, f"GPRO_API_ENABLED={str(enabled).lower()}")
    print_item("Token", token_present, "configurado e oculto" if token_present else "ausente")
    print_item("URL base", base_url.startswith(("https://", "http://")), base_url or "ausente")

    missing_required = [key for key in REQUIRED_ENDPOINTS if not env.get(key, "")]
    missing_optional = [key for key in OPTIONAL_ENDPOINTS if not env.get(key, "")]
    print_item(
        "Endpoints obrigatórios",
        not missing_required,
        "configurados" if not missing_required else "vazios: " + ", ".join(missing_required),
    )
    print_item(
        "Endpoints opcionais",
        not missing_optional,
        "configurados" if not missing_optional else "vazios: " + ", ".join(missing_optional),
    )

    print("\nCONCLUSÃO")
    print("-" * 52)
    if not catalog_ok:
        print("1. O catálogo da planilha ainda não está disponível para a interface.")
    else:
        print("1. O catálogo da planilha está disponível e não precisa ser reimportado a cada uso.")
    if enabled and token_present and missing_required:
        print("2. A API aparece como pendente porque os endpoints obrigatórios estão vazios.")
    elif enabled and token_present and not missing_required:
        print("2. A configuração mínima da API está presente; o próximo teste é a chamada real.")
    else:
        print("2. A API ainda não possui habilitação e token completos.")
    print("3. Este diagnóstico não altera nenhum arquivo e não exibe o token.")

    all_minimum = catalog_ok and db_ok and openpyxl_ok and enabled and token_present and not missing_required
    return 0 if all_minimum else 2


if __name__ == "__main__":
    raise SystemExit(main())
