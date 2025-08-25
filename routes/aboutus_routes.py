from flask import Blueprint, render_template, redirect 

bp = Blueprint('aboutus_routes', __name__)

@bp.route("/about-us", methods=["GET", "POST"])
def about_us():
    return render_template("about-us.html", active_page="about-us")