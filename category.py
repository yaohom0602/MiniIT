from flask import (
    Blueprint, render_template, flash,
    redirect, url_for, request
)

from database import (
    create_table,
    add_category,
    view_categories,
    edit_category,
    delete_category,
    
)

category_bp = Blueprint("category", __name__)

@category_bp.route("/manage_categories")
def manage_categories():
    categories = view_categories()

    return render_template(
    "manage_categories.html",
    categories = categories
    
    )

@category_bp.route("/add_category")
def add_new_category():
    category = request.form.get("category")

    success = add_category(category)

    if success:
        flash("Added new category successfully")
    else:
        flash("This category already exists")

    return redirect(url_for("category.manage_categories"))