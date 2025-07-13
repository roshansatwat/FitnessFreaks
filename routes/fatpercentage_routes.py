from flask import Blueprint, render_template, redirect 

bp = Blueprint('bmi_routes', __name__)

@bp.route('/fatpercentage')
def fatpercentage_page():
    return render_template("fatpercentage.html")