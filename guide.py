from flask import Blueprint, redirect, url_for, request

from admin import validate_csrf_token

guide_bp = Blueprint("guide", __name__)

# Change this text when "What's new" changes, so everyone sees the popup again
WELCOME_VERSION = "2026-12-a"

# One entry per guide step. "key" matches a CSS class in style.css
TOUR_STEPS = [
    {"key": "search",
     "title": "Search",
     "text": "Type a location name like Mixue and press Search. The map then shows only the matching locations."},

    {"key": "results",
     "title": "Search results",
     "text": "Matches appear here. Click one to zoom to it on the map."},

    {"key": "filters",
     "title": "Category filters",
     "text": "Click a category to see everything in it. This also clears your search."},

    {"key": "map",
     "title": "Markers",
     "text": "Click any marker to see the location's name, category and description."},

    {"key": "feedback",
     "title": "Report / Feedback",
     "text": "Found wrong information or a bug? Send it to the admins here."},

    {"key": "admin",
     "title": "Admin area",
     "text": "Admins sign in here to manage locations and categories and to read feedback."},
]


@guide_bp.route("/welcome/dismiss", methods=["POST"])
def dismiss_welcome():
    validate_csrf_token()

    # Only two possible destinations, so nothing from the form can redirect elsewhere
    if request.form.get("start_tour") == "1":
        response = redirect(url_for("home", tour=1))
    else:
        response = redirect(url_for("home"))

    response.set_cookie(
        "welcome_seen",
        WELCOME_VERSION,
        max_age=60 * 60 * 24 * 365,
        samesite="Lax",
        httponly=True
    )

    return response