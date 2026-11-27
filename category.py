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

@category_bp.route("/manage_category")
def manage_category():
    categories = view_categories()
    return render_template(
    "manage_category.html",
    categories = categories
    
    )