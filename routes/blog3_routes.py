from flask import Blueprint, render_template, redirect 

bp = Blueprint('blog3_routes', __name__)

@bp.route("/blog/3/tracking-progress-body-postivity", methods=["GET", "POST"])
def blog3():
    return render_template("blog3.html", active_page="blog3")