import os
import json
from difflib import get_close_matches
from pathlib import Path
from urllib.parse import quote, unquote

from flask import Flask, render_template, request, make_response, redirect, url_for, jsonify, abort
from admin import admin_bp, init_db, validate_csrf_token
from database import (
    create_table, view_categories, view_saved_locations, search_locations,
    get_chat_messages, add_walking_path, view_walking_paths,
    delete_walking_path, calculate_walking_route,log_search
)
from chatbot import chatbot_bp, get_chat_id, attach_chat_cookie, HISTORY_SHOWN, MAX_MESSAGE_LENGTH
from location import location_bp
from category import category_bp
from dashboard import dashboard_bp
from guide import guide_bp, TOUR_STEPS, WELCOME_VERSION
from venue import decode_venue_code

app = Flask(__name__)
app.secret_key = "MMU"

app.register_blueprint(location_bp)
app.register_blueprint(category_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(guide_bp)
app.register_blueprint(chatbot_bp)

BASE_DIR = Path(__file__).resolve().parent
app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY", "dev-only-change-this-secret"
)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.register_blueprint(admin_bp)

HISTORY_COOKIE = "search_history"
HISTORY_LIMIT = 5


def load_history():
    raw = request.cookies.get(HISTORY_COOKIE)
    if not raw:
        return []
    try:
        items = json.loads(unquote(raw))
    except ValueError:
        return []
    if not isinstance(items, list):
        return []
    return [item[:50] for item in items if isinstance(item, str)][:HISTORY_LIMIT]


def add_to_history(history, query):
    history = [item for item in history if item.lower() != query.lower()]
    history.insert(0, query[:50])
    return history[:HISTORY_LIMIT]


@app.route("/")
def home():
    tour = request.args.get("tour", type=int)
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

    query = "" if is_guide else request.args.get("q", "").strip()
    selected_id = request.args.get("location", type=int)
    categories = view_categories()
    saved_locations = view_saved_locations()
    results = []
    venue = None
    venue_error = None
    suggestion = None

    if query:
        decoded = decode_venue_code(query, saved_locations)

        if decoded is None:
            # Not a venue code, so use the normal search
            results = search_locations(query)
            if query and selected_id is None:
                log_search(query, len(results))
            
        elif decoded.get("ok"):
            venue = decoded
            # One result that points to the building's marker
            results = [{
                "id": decoded["building_id"],
                "name": decoded["code"],
                "category": f"{decoded['building']} · {decoded['wing']}",
                "description": decoded["summary"],
            }]
        else:
            venue_error = decoded["error"]
        # SMART SEARCH SUGGESTION
    if query and not results and not venue_error:

        location_names = [
            location["name"] for location in saved_locations
        ]

        matches = get_close_matches(
            query.casefold(),
            [name.casefold() for name in location_names],
            n=1,
            cutoff=0.55
        )

        if matches:
            suggestion = next(
                name for name in location_names
                if name.casefold() == matches[0]
            )
            
    history = load_history()
    save_history = bool(query) and len(results) > 0
    if save_history:
        history = add_to_history(history, query)

    selected = next(
        (loc for loc in saved_locations if loc["id"] == selected_id), None
    )
    chat_id, chat_is_new = get_chat_id()
    chat_messages = get_chat_messages(chat_id, HISTORY_SHOWN)

    response = make_response(render_template(
        "index.html",
        categories=categories,
        saved_locations=saved_locations,
        query=query,
        results=results,
        selected=selected,
        tour=tour,
        tour_step=tour_step,
        tour_total=len(TOUR_STEPS),
        show_welcome=show_welcome,
        is_guide=is_guide,
        search_history=history,
        chat_messages=chat_messages,
        chat_max_length=MAX_MESSAGE_LENGTH,
        venue=venue,
        venue_error=venue_error,
        suggestion=suggestion,
    ))

    if save_history:
        response.set_cookie(
            HISTORY_COOKIE, quote(json.dumps(history)),
            max_age=60 * 60 * 24 * 30, samesite="Lax", httponly=True
        )
    attach_chat_cookie(response, chat_id, chat_is_new)
    return response


@app.route("/search/clear", methods=["POST"])
def clear_history():
    validate_csrf_token()
    response = redirect(url_for("home"))
    response.delete_cookie(HISTORY_COOKIE)
    return response


# Private drawing page: use only on this laptop at http://127.0.0.1:5000/draw_paths.
# Do not expose the Flask server through Cloudflare Tunnel while this tool exists.
@app.route("/draw_paths")
def draw_paths_page():
    return render_template("draw_paths.html")


@app.route("/api/walking_paths", methods=["GET"])
def api_get_walking_paths():
    return jsonify(view_walking_paths())


@app.route("/api/walking_paths", methods=["POST"])
def api_save_walking_path():
    data = request.get_json(silent=True) or {}
    path_name = str(data.get("path_name", "")).strip()
    coordinates = data.get("coordinates")

    if not path_name or len(path_name) > 100:
        return jsonify({"error": "Enter a path name (maximum 100 characters)."}), 400
    if not isinstance(coordinates, list) or len(coordinates) < 2:
        return jsonify({"error": "A path needs at least two points."}), 400

    clean_coordinates = []
    for point in coordinates:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            return jsonify({"error": "Invalid coordinate format."}), 400
        try:
            lat, lng = float(point[0]), float(point[1])
        except (TypeError, ValueError):
            return jsonify({"error": "Coordinates must be numbers."}), 400
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            return jsonify({"error": "Coordinate is outside valid bounds."}), 400
        clean_coordinates.append([lat, lng])

    if not add_walking_path(path_name, clean_coordinates):
        return jsonify({"error": "Could not save this path."}), 500
    return jsonify({"message": "Path saved successfully."}), 201

@app.route("/api/walking_route", methods=["POST"])
def api_walking_route():
    data = request.get_json(silent=True) or {}
    destination_id = data.get("destination_id")
    try:
        destination_id = int(destination_id)
        start_latitude = float(data.get("latitude"))
        start_longitude = float(data.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({
            "error": "Invalid GPS position or destination."
        }), 400
    destination = next(
        (
            location for location in view_saved_locations()
            if int(location["id"]) == destination_id
        ),
        None
    )
    if destination is None:
        return jsonify({
            "error": "Destination was not found."
        }), 404
    result = calculate_walking_route(
        start_latitude,
        start_longitude,
        destination["latitude"],
        destination["longitude"]
    )
    if not result.get("ok"):
        return jsonify({
            "error": result.get("error", "Could not calculate route.")
        }), 404
    return jsonify({
        "coordinates": result["coordinates"],
        "distance": result["distance"]
    })

@app.route("/api/walking_paths/<int:path_id>", methods=["DELETE"])
def api_delete_walking_path(path_id):
    if not delete_walking_path(path_id):
        return jsonify({"error": "Path not found."}), 404
    return jsonify({"message": "Path deleted."})

if __name__ == "__main__":
    init_db()
    create_table()
    # Local laptop only. Do not change host to 0.0.0.0.
    app.run(host="127.0.0.1", port=5000, debug=True)
