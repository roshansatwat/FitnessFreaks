from flask import Blueprint, render_template, redirect 

bp = Blueprint('blog1_routes', __name__)

@bp.route("/blog/1/answering-the-top-beginner-questions", methods=["GET", "POST"])
def blog1():
    return render_template("blog1.html", active_page="blog1")