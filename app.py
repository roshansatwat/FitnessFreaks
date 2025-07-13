from flask import Flask, redirect, render_template, request, session, jsonify
from flask_session import Session
from email_validator import validate_email, EmailNotValidError
from functools import wraps 
import sqlite3
import bcrypt 
import uuid
import os 
import requests

# Create flask app
app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", os.urandom(24))

# Configures session to use filesystem
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_FILE_DIR"] = os.path.join(os.getcwd(), "flask_session")
app.config["SESSION_PERMANENT"] = False  
Session(app)
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Makes sure the user has a session id to access the web application
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

# Makes sure if the user is already logged in or not 
def already_logged(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id"):
            return redirect("/home")
        return f(*args, **kwargs)

    return decorated_function

@app.route("/")
@already_logged
def main_page():
    return render_template("homepage3.html")

@app.route("/2")
@already_logged
def main_page_test():
    return render_template("homepage.html")

@app.route("/bmi")
@already_logged
def bmi_page():
    return render_template("bmi.html")

@app.route("/fatpercentage")
@already_logged
def fatpercentage_page():
    return render_template("fatpercentage.html")

@app.route("/blogs")
@already_logged
def blogs_page():
    return render_template("blogs.html")

@app.route("/meal")
@already_logged
def meal_page():
    return render_template("meal_planner.html")

if __name__ == "__main__":
    app.run(debug=True)