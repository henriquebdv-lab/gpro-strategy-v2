import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-local-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'gpro_v2.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GPRO_API_ENABLED = os.getenv("GPRO_API_ENABLED", "false").lower() == "true"
