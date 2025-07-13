from flask import Blueprint, render_template, redirect

bp = Blueprint('meal_routes', __name__)

@bp.route('/meals')
def meals_page():
    return render_template("meals.html")
