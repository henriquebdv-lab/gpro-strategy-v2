import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)


def database_uri() -> str:
    configured = (os.getenv("DATABASE_URL") or "").strip()
    if not configured:
        return f"sqlite:///{(INSTANCE_DIR / 'gpro_v2.db').as_posix()}"
    relative_prefix = "sqlite:///instance/"
    if configured.startswith(relative_prefix):
        filename = configured[len(relative_prefix):]
        return f"sqlite:///{(INSTANCE_DIR / filename).resolve().as_posix()}"
    return configured


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-local-change-me")
    SQLALCHEMY_DATABASE_URI = database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GPRO_API_ENABLED = os.getenv("GPRO_API_ENABLED", "false").lower() == "true"
    COMMUNITY_TRACKS_PATH = os.getenv(
        "COMMUNITY_TRACKS_PATH",
        str(BASE_DIR / "data" / "community_model" / "tracks.json"),
    )
