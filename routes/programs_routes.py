from flask import Blueprint, render_template, redirect, request, jsonify
from utils.validations import validate_user_email
from utils.database import get_all_emails, add_subscriber
from utils.ai_helpers import get_geolocation

bp = Blueprint('programs_routes', __name__)

@bp.route("/api/programs", methods=["POST"])
def collect_email():
    data = request.get_json()
    email = data.get('email') if data else None
    timezone  = data.get('timezone') if data else None
    existing_emails = set(get_all_emails())
    if not email or not validate_user_email(email, existing_emails):
        return jsonify({"success": False, "error": "Invalid or existing email."}), 400
    
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    location = get_geolocation(ip_address)

    add_subscriber(email, location['country'], location['city'], None)

    # Here you would typically save the email to your database
    return jsonify({"success": True, "message": "Email collected successfully!"}), 200

@bp.route("/programs", methods=["GET", "POST"])
def programs():
    return render_template("programs.html", active_page="programs")