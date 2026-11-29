from flask import (
    Blueprint, render_template, flash,
    redirect, url_for, request
)

from database import (
    add_location,
    view_locations,
    view_available_markers,
    view_saved_locations,
    update_location,
    delete_location,
    view_categories
)

location_bp = Blueprint("location", __name__)


# Manage Locations page
@location_bp.route("/manage_locations")
def manage_locations():

    categories = view_categories()
    locations = view_locations()
    available_markers = view_available_markers()
    saved_locations = view_saved_locations()

    return render_template(
        "manage_locations.html",
        locations=locations,
        categories = categories,
        available_markers=available_markers,
        saved_locations=saved_locations
    )


# Add a new location
@location_bp.route("/add_locations", methods=["POST"])
def add_new_location():
<<<<<<< HEAD
    room_code = request.form.get("room_code","").strip()
    category_id = request.form.get("category_id",type=int)

    success = add_location(room_code, category_id)

    if success:
        flash("Added new location successfully")
=======

    room_code = request.form.get("room_code")
    category = request.form.get("category")
    description = request.form.get("location_description", "")
    marker_id = request.form.get("marker_id", type=int)

    if marker_id is None:
        flash("Please select a marker first.")
        return redirect(url_for("location.manage_locations"))

    success = add_location(
        room_code,
        category,
        description,
        marker_id
    )

    if success:
        flash("Location added successfully.")
>>>>>>> main
    else:
        flash("This location or marker already exists.")

    return redirect(url_for("location.manage_locations"))


# Edit an existing location
@location_bp.route("/edit_location/<location_id>", methods=["POST"])
def edit_location(location_id):

    room_code = request.form.get("room_code")
    category_id = request.form.get("category_id")
    description = request.form.get("location_description")

    success = update_location(
        location_id,
        room_code,
<<<<<<< HEAD
        category_id,
        description,
=======
        category,
        description
>>>>>>> main
    )

    if success:
        flash("Location updated.")
    else:
        flash("Unable to update location.")

    return redirect(url_for("location.manage_locations"))


# Delete a location
@location_bp.route("/delete_location/<int:location_id>", methods=["POST"])
def remove_location(location_id):

    success = delete_location(location_id)

    if success:
        flash("Location deleted.")
    else:
        flash("Location not found.")

    return redirect(url_for("location.manage_locations"))