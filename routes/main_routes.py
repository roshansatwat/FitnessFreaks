from flask import Blueprint, render_template, redirect, session 

bp = Blueprint('main_routes', __name__)

@bp.route('/')
def landing_page():
    return render_template("homepage3.html")

@bp.route('/2')
def landing_page_test():
    return render_template("homepage.html")