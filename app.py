import os
from pathlib import Path

import json
from urllib.parse import quote, unquote

from flask import Flask, render_template, request, make_response, redirect, url_for
from admin import admin_bp, init_db, validate_csrf_token

from database import create_table, view_categories,view_saved_locations,search_locations,get_chat_messages
from chatbot import chatbot_bp, get_chat_id, attach_chat_cookie,HISTORY_SHOWN, MAX_MESSAGE_LENGTH
from location import location_bp
from category import category_bp
from dashboard import dashboard_bp
from chatbot import chatbot_bp

from guide import guide_bp, TOUR_STEPS, WELCOME_VERSION



app = Flask(__name__)
app.secret_key = "MMU"

# Register location routes
app.register_blueprint(location_bp)
app.register_blueprint(category_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(guide_bp)
app.register_blueprint(chatbot_bp)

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

    # The cookie can be edited by the user, so only accept a list of short strings
    if not isinstance(items, list):
        return []

    return [i[:50] for i in items if isinstance(i, str)][:HISTORY_LIMIT]


def add_to_history(history, query):
    # Remove an older copy of the same search, then put it first
    history = [h for h in history if h.lower() != query.lower()]
    history.insert(0, query[:50])
    return history[:HISTORY_LIMIT]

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
    history = load_history()
    save_history = bool(query) and len(results) > 0
    if save_history:
        history = add_to_history(history, query)

    selected = next(
        (loc for loc in saved_locations if loc["id"] == selected_id),
        None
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
        chat_max_length=MAX_MESSAGE_LENGTH
    ))

    if save_history:
        response.set_cookie(
            HISTORY_COOKIE,
            quote(json.dumps(history)),
            max_age=60 * 60 * 24 * 30,   
            samesite="Lax",
            httponly=True
        )

    attach_chat_cookie(response, chat_id, chat_is_new)
    return response


@app.route("/search/clear", methods=["POST"])
def clear_history():
    validate_csrf_token()

    response = redirect(url_for("home"))
    response.delete_cookie(HISTORY_COOKIE)
    return response

if __name__ == "__main__":
    init_db()
    create_table()
    app.run(debug=True)
