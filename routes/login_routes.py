from flask import Blueprint, render_template, redirect 

bp = Blueprint('login_routes', __name__)

@bp.route("/login", methods=["GET", "POST"])
def about_us():
    return render_template("login.html", active_page="login")