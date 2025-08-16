from flask import Blueprint, render_template, redirect, session, request

bp = Blueprint('blog_routes', __name__)

@bp.route('/blog', methods=["GET", "POST"])
def blogs_page():
    if request.method == "GET":
        return render_template("blogs.html", active_page="blog")
    else: 
        return redirect('/blog')