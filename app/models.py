from datetime import datetime, timezone

from .extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class Profile(db.Model):
    __tablename__ = "profiles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)


class Race(db.Model):
    __tablename__ = "races"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    season = db.Column(db.Integer, nullable=False)
    race_number = db.Column(db.Integer, nullable=False)
    track_name = db.Column(db.String(120), nullable=False)
    raw_json_path = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    __table_args__ = (
        db.UniqueConstraint("profile_id", "season", "race_number", name="uq_race_profile"),
    )


class Measurement(db.Model):
    __tablename__ = "measurements"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    race_id = db.Column(db.Integer, db.ForeignKey("races.id"))
    source_type = db.Column(db.String(40), nullable=False)
    compound = db.Column(db.String(40))
    litres_per_lap = db.Column(db.Float)
    litres_per_km = db.Column(db.Float)
    tyre_pct_per_lap = db.Column(db.Float)
    tyre_pct_per_km = db.Column(db.Float)
    confidence = db.Column(db.String(20), nullable=False, default="baixa")
    source_summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
