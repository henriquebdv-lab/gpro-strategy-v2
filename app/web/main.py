from flask import Blueprint, render_template, request

from app.domain.strategy import calculate_strategy

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET", "POST"])
def index():
    form = {
        "track_name": "",
        "total_laps": "",
        "litres_per_lap": "",
        "tyre_laps": "",
        "margin_pct": "5",
        "compound": "Medio",
    }
    result = None
    error = None

    if request.method == "POST":
        form.update({key: request.form.get(key, "") for key in form})
        try:
            result = calculate_strategy(
                track_name=form["track_name"].strip() or "Pista atual",
                total_laps=int(form["total_laps"]),
                litres_per_lap=float(form["litres_per_lap"].replace(",", ".")),
                tyre_laps=int(form["tyre_laps"]),
                margin_pct=float(form["margin_pct"].replace(",", ".")),
                compound=form["compound"],
            )
        except (ValueError, TypeError) as exc:
            error = f"Dados invalidos: {exc}"

    return render_template("index.html", form=form, result=result, error=error)
