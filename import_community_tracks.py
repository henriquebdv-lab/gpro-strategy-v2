import argparse
from pathlib import Path

from app.services.spreadsheet_reference import export_versioned_catalog


def main():
    parser = argparse.ArgumentParser(description="Importa a aba Tracks para catalogo JSON versionado")
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/community_model/tracks.json"),
    )
    args = parser.parse_args()
    document = export_versioned_catalog(args.workbook, args.output, source_version=args.version)
    print(f"Importadas {document['track_count']} pistas para {args.output}")
    print(f"SHA-256 da planilha: {document['source_sha256']}")


if __name__ == "__main__":
    main()
