from flask import (
    Blueprint, render_template, flash,
    redirect, url_for, request
)

from database import (
    create_table,
    add_category,
    view_categories_with_locations,
    update_category,
    delete_category,
    
)
from admin import admin_required

category_bp = Blueprint("category", __name__)

@category_bp.route("/manage_categories")
@admin_required
def manage_categories():
    categories = view_categories_with_locations()

    return render_template(
    "manage_categories.html",
    categories = categories
    
    )

@category_bp.route("/add_category" ,methods = ["POST"])
def add_new_category():
    category = request.form.get("category")
    svglink = request.form.get("svglink")
    
    success = add_category(category,svglink)

    if success:
        flash("Added new category successfully")
    else:
        flash("This category already exists")

    return redirect(url_for("category.manage_categories"))

@category_bp.route("/edit_category/<category_id>", methods = ["POST"])
def edit_category(category_id):
    category_name = request.form.get("category")
    svglink = request.form.get("svglink")

    success = update_category (
        category_id,
        category_name,
        svglink
    )

    if success:
        flash("Category updated successfully")
    else:
        flash("Unable to update")

    return redirect(url_for("category.manage_categories"))

@category_bp.route("/delete_category/<category_id>",methods = ["POST"])
def remove_category(category_id):
    success = delete_category(category_id)

    if success :
        flash("Category deleted successfully")

    else:
        flash("Unable to delete")

    return redirect(url_for("category.manage_categories"))