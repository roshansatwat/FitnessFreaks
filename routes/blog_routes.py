from flask import Blueprint, render_template, redirect, session

bp = Blueprint('blog_routes', __name__)

@bp.route('/blogs')
def blogs_page():
    return render_template("blogs.html")