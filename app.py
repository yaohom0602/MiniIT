import os
from pathlib import Path

from flask import Flask, render_template,request

from admin import admin_bp, init_db


from database import create_table, view_categories,view_saved_locations,search_locations
from location import location_bp
from category import category_bp
from dashboard import dashboard_bp
from guide import guide_bp, TOUR_STEPS, WELCOME_VERSION


app = Flask(__name__)
app.secret_key = "MMU"

# Register location routes
app.register_blueprint(location_bp)
app.register_blueprint(category_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(guide_bp)

BASE_DIR = Path(__file__).resolve().parent

# Flask configuration
app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "dev-only-change-this-secret"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Register Blueprints
app.register_blueprint(admin_bp)



@app.route("/")
def home():
    #Guide 
    tour = request.args.get("tour",type=int)
    tour_step = None
    if tour is not None and 1 <= tour <= len(TOUR_STEPS):
        tour_step = TOUR_STEPS[tour - 1]
    else:
        tour = None

    is_guide = tour_step is not None
    
    show_welcome = tour_step is None and (
        request.args.get("welcome") == "1"
        or request.cookies.get("welcome_seen") != WELCOME_VERSION
    )
    #Search
    query = "" if is_guide else request.args.get("q","").strip()
    selected_id = request.args.get("location",type=int)

    categories = view_categories()
    saved_locations = view_saved_locations()

    results = search_locations(query) if query else[]

    selected = next(
        (loc for loc in saved_locations if loc["id"] == selected_id),
        None
    )

    return render_template(
        "index.html",
        categories=categories,
        saved_locations=saved_locations,
        query=query,
        results=results,
        selected= selected,
        tour=tour,
        tour_step=tour_step,
        tour_total=len(TOUR_STEPS),
        show_welcome=show_welcome,
        is_guide =is_guide
    )

if __name__ == "__main__":
    init_db()
    create_table()
    app.run(debug=True)
