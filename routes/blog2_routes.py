from flask import Blueprint, render_template, redirect 

bp = Blueprint('blog2_routes', __name__)

@bp.route("/blog/2/grip-gear-breakdown", methods=["GET", "POST"])
def blog2():
    return render_template("blog2.html", active_page="blog2")