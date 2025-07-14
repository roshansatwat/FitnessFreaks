from flask import Blueprint, render_template, redirect

bp = Blueprint('meal_routes', __name__)

@bp.route('/meal')
def meals_page():
    return render_template("meal_planner.html")
