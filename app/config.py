import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)


def database_uri() -> str:
    configured = (os.getenv("DATABASE_URL") or "").strip()

    if not configured:
        return f"sqlite:///{INSTANCE_DIR / 'gpro_v2.db'}"

    # Em SQLite, um caminho relativo como sqlite:///instance/gpro_v2.db pode
    # ser reinterpretado pelo Flask-SQLAlchemy em relacao ao instance_path.
    # Normalizamos para um caminho absoluto na raiz deste projeto.
    prefix = "sqlite:///"
    if configured.startswith(prefix) and not configured.startswith("sqlite:////"):
        relative_path = configured[len(prefix):]
        absolute_path = (BASE_DIR / relative_path).resolve()
        absolute_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{absolute_path}"

    return configured


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-local-change-me")
    SQLALCHEMY_DATABASE_URI = database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GPRO_API_ENABLED = os.getenv("GPRO_API_ENABLED", "false").lower() == "true"
