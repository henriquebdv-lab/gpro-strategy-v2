from flask import Blueprint, current_app, render_template

from app.services.application import build_dashboard_state

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("dashboard.html", state=build_dashboard_state(current_app.config))


@main_bp.get("/health")
def health():
    return {"status": "ok", "application": "gpro-strategy-v2"}
