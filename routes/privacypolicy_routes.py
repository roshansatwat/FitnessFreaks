from flask import Blueprint, render_template, redirect 

bp = Blueprint('privacypolicy_routes', __name__)

@bp.route("/privacy-policy", methods=["GET", "POST"])
def about_us():
    return render_template("privacy-policy.html", active_page="privacy-policy")