from flask import Blueprint, render_template, redirect 

bp = Blueprint('contactus_routes', __name__)

@bp.route("/contact-us", methods=["GET", "POST"])
def about_us():
    return render_template("contact-us.html", active_page="contact-us")