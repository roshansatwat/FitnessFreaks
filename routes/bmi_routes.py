from flask import Blueprint, render_template, redirect 

bp = Blueprint('bmi_routes', __name__)

@bp.route('/bmi')
def bmi_page():
    return render_template("bmi.html")