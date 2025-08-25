from flask import Blueprint, render_template, redirect 

bp = Blueprint('bmi_routes', __name__)

@bp.route("/tools/bmi-calculator", methods=["GET", "POST"])
def bmi_page():
    return render_template("bmi.html", active_page="bmi-calculator")