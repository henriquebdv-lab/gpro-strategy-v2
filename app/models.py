from datetime import datetime, timezone

from .extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class Profile(db.Model):
    __tablename__ = "profiles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    token_env_name = db.Column(db.String(80), nullable=False, default="GPRO_API_TOKEN")
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)


class Track(db.Model):
    __tablename__ = "tracks"
    id = db.Column(db.Integer, primary_key=True)
    canonical_name = db.Column(db.String(120), nullable=False, unique=True)
    api_name = db.Column(db.String(120))
    laps = db.Column(db.Integer)
    lap_km = db.Column(db.Float)
    race_km = db.Column(db.Float)
    fuel_category = db.Column(db.String(40))
    tyre_wear_category = db.Column(db.String(40))
    pit_seconds = db.Column(db.Float)
    downforce = db.Column(db.String(40))
    suspension = db.Column(db.String(40))
    overtaking = db.Column(db.String(40))
    power = db.Column(db.Integer)
    handling = db.Column(db.Integer)
    acceleration = db.Column(db.Integer)
    corners = db.Column(db.Integer)
    source = db.Column(db.String(80), nullable=False)
    source_version = db.Column(db.String(80), nullable=False)


class Race(db.Model):
    __tablename__ = "races"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    track_id = db.Column(db.Integer, db.ForeignKey("tracks.id"))
    season = db.Column(db.Integer, nullable=False)
    race_number = db.Column(db.Integer, nullable=False)
    raw_json_path = db.Column(db.String(255))
    imported_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    __table_args__ = (db.UniqueConstraint("profile_id", "season", "race_number", name="uq_race_profile"),)


class Measurement(db.Model):
    __tablename__ = "measurements"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    race_id = db.Column(db.Integer, db.ForeignKey("races.id"))
    source_type = db.Column(db.String(40), nullable=False)
    source_version = db.Column(db.String(80), nullable=False)
    compound = db.Column(db.String(40))
    weather = db.Column(db.String(40))
    temperature = db.Column(db.Float)
    litres_per_lap = db.Column(db.Float)
    litres_per_km = db.Column(db.Float)
    tyre_pct_per_lap = db.Column(db.Float)
    tyre_pct_per_km = db.Column(db.Float)
    original_unit = db.Column(db.String(40), nullable=False)
    conversion_description = db.Column(db.Text, nullable=False)
    confidence = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)


class CommunityModelVersion(db.Model):
    __tablename__ = "community_model_versions"
    id = db.Column(db.Integer, primary_key=True)
    source_name = db.Column(db.String(100), nullable=False)
    source_file = db.Column(db.String(255), nullable=False)
    version_date = db.Column(db.String(40), nullable=False)
    checksum = db.Column(db.String(64), nullable=False, unique=True)
    active = db.Column(db.Boolean, nullable=False, default=True)


class Prediction(db.Model):
    __tablename__ = "predictions"
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    race_id = db.Column(db.Integer, db.ForeignKey("races.id"))
    prediction_type = db.Column(db.String(40), nullable=False)
    result_json = db.Column(db.Text, nullable=False)
    source_summary = db.Column(db.Text, nullable=False)
    confidence = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
