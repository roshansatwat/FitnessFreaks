from flask import Blueprint, render_template, redirect 

bp = Blueprint('fatpercentage_routes', __name__)

@bp.route("/tools/body-fat-calculator", methods=["GET", "POST"])
def fatpercentage_page():
    return render_template("fatpercentage.html", active_page="body-fat-calculator")