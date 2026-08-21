"""Migração segura do banco inicial da GPRO Strategy V2 para o esquema consolidado.

Uso, na raiz do projeto e com o ambiente virtual ativo:
    python migrate_v2_database.py

O script cria um backup antes de alterar o banco e pode ser executado novamente.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil
import sqlite3

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "instance" / "gpro_v2.db"


def columns(connection: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')}


def table_exists(connection: sqlite3.Connection, table: str) -> bool:
    row = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    return row is not None


def add_column(connection: sqlite3.Connection, table: str, definition: str) -> None:
    name = definition.split()[0]
    if name not in columns(connection, table):
        connection.execute(f'ALTER TABLE "{table}" ADD COLUMN {definition}')
        print(f"ADICIONADA: {table}.{name}")
    else:
        print(f"OK: {table}.{name}")


def main() -> None:
    if not DB_PATH.is_file():
        raise SystemExit(f"Banco não encontrado: {DB_PATH}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = DB_PATH.with_name(f"gpro_v2_antes_migracao_{timestamp}.db")
    shutil.copy2(DB_PATH, backup_path)
    print(f"BACKUP: {backup_path}")

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")

        if not table_exists(connection, "profiles"):
            raise RuntimeError("Tabela profiles não encontrada")

        add_column(connection, "profiles", "token_env_name VARCHAR(80) NOT NULL DEFAULT 'GPRO_API_TOKEN'")

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY,
                canonical_name VARCHAR(120) NOT NULL UNIQUE,
                api_name VARCHAR(120),
                laps INTEGER,
                lap_km FLOAT,
                race_km FLOAT,
                fuel_category VARCHAR(40),
                tyre_wear_category VARCHAR(40),
                pit_seconds FLOAT,
                downforce VARCHAR(40),
                suspension VARCHAR(40),
                overtaking VARCHAR(40),
                power INTEGER,
                handling INTEGER,
                acceleration INTEGER,
                corners INTEGER,
                source VARCHAR(80) NOT NULL,
                source_version VARCHAR(80) NOT NULL
            )
            """
        )

        if table_exists(connection, "races"):
            add_column(connection, "races", "track_id INTEGER REFERENCES tracks(id)")
            add_column(connection, "races", "imported_at DATETIME")
            race_cols = columns(connection, "races")
            if "created_at" in race_cols:
                connection.execute(
                    "UPDATE races SET imported_at = COALESCE(imported_at, created_at)"
                )
            else:
                connection.execute(
                    "UPDATE races SET imported_at = COALESCE(imported_at, CURRENT_TIMESTAMP)"
                )

        if table_exists(connection, "measurements"):
            add_column(connection, "measurements", "source_version VARCHAR(80) NOT NULL DEFAULT 'legacy_v2_initial'")
            add_column(connection, "measurements", "weather VARCHAR(40)")
            add_column(connection, "measurements", "temperature FLOAT")
            add_column(connection, "measurements", "original_unit VARCHAR(40) NOT NULL DEFAULT 'unknown_legacy'")
            add_column(connection, "measurements", "conversion_description TEXT NOT NULL DEFAULT 'Registro anterior à migração; revisar antes de usar em calibração'")

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS community_model_versions (
                id INTEGER PRIMARY KEY,
                source_name VARCHAR(100) NOT NULL,
                source_file VARCHAR(255) NOT NULL,
                version_date VARCHAR(40) NOT NULL,
                checksum VARCHAR(64) NOT NULL UNIQUE,
                active BOOLEAN NOT NULL DEFAULT 1
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY,
                profile_id INTEGER NOT NULL REFERENCES profiles(id),
                race_id INTEGER REFERENCES races(id),
                prediction_type VARCHAR(40) NOT NULL,
                result_json TEXT NOT NULL,
                source_summary TEXT NOT NULL,
                confidence VARCHAR(20) NOT NULL,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.commit()
        check = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if check != "ok":
            raise RuntimeError(f"Falha na verificação do SQLite: {check}")
        print("MIGRACAO_OK")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    main()
