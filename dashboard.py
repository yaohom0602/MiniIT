from flask import (
    Blueprint, render_template, flash,
    redirect, url_for, request
)

from admin import admin_required, validate_csrf_token

from database import (
    FEEDBACK_TYPES,
    add_feedback,
    view_feedback,
    set_feedback_status,
    delete_feedback,
    get_dashboard_stats,
    view_locations,
    get_top_searches,
    get_failed_searches
)


dashboard_bp = Blueprint("dashboard", __name__)

STATUS_FILTERS = ("new", "resolved", "all")

@dashboard_bp.route("/feedback", methods=["GET", "POST"])
def feedback():

    if request.method == "POST":
        validate_csrf_token()

        feedback_type = request.form.get("feedback_type", "")
        location_id = request.form.get("location_id", type=int)
        message = request.form.get("message", "").strip()

        if feedback_type not in FEEDBACK_TYPES:
            flash("Please choose a feedback type.", "feedback")
        elif not message:
            flash("Please write your message.", "feedback")
        elif len(message) > 1000:
            flash("Message is too long (maximum 1000 characters).", "feedback")
        else:
            add_feedback(feedback_type, location_id, message)
            flash("Thank you! Your feedback has been sent.", "feedback")

        return redirect(url_for("home"))

    return render_template(
        "feedback.html",
        locations=view_locations(),
        feedback_types=FEEDBACK_TYPES
        
    )


@dashboard_bp.route("/admin/dashboard")
@admin_required
def admin_dashboard():

    status = request.args.get("status", "new")
    if status not in STATUS_FILTERS:
        status = "new"

    return render_template(
        "admin_dashboard.html",
        stats=get_dashboard_stats(),
        feedback_list=view_feedback(status),
        status=status,
        top_searches=get_top_searches(),
        failed_searches=get_failed_searches()
    )

@dashboard_bp.route("/admin/feedback/<int:feedback_id>/status", methods=["POST"])
@admin_required
def change_feedback_status(feedback_id):
    validate_csrf_token()

    new_status = request.form.get("status", "")
    return_status = request.form.get("return_status", "new")

    if new_status in ("new", "resolved"):
        set_feedback_status(feedback_id, new_status)

    if return_status not in STATUS_FILTERS:
        return_status = "new"

    return redirect(url_for("dashboard.admin_dashboard", status=return_status))

@dashboard_bp.route("/admin/feedback/<int:feedback_id>/delete", methods=["POST"])
@admin_required
def remove_feedback(feedback_id):
    validate_csrf_token()

    return_status = request.form.get("return_status", "new")
    if return_status not in STATUS_FILTERS:
        return_status = "new"

    delete_feedback(feedback_id)

    return redirect(url_for("dashboard.admin_dashboard", status=return_status))