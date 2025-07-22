from flask import Blueprint, render_template, redirect, request, jsonify
from flask_cors import CORS, cross_origin
from utils.validations import validate_user_email
from utils.database import get_all_emails, add_subscriber
from utils.ai_helpers import get_geolocation

allowed_origins=[
    "https://127.0.0.1:5000",
]

bp = Blueprint('main_routes', __name__)
@bp.route("/api/newsletter", methods=["POST"])
@cross_origin(origins=allowed_origins)
def subscribe_newsletter():
    data = request.get_json()
    email = data.get('email') if data else None
    timezone  = data.get('timezone') if data else None

    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    location = get_geolocation(ip_address)

    print(email, location['country'], location['city'], timezone)
    existing_emails = set(get_all_emails())
    is_valid, result = validate_user_email(email, existing_emails)

    if not is_valid:
        return jsonify({"success": False, "error": result}), 400
    
    success = add_subscriber(result, location['country'], location['city'], timezone)
    if not success:
        return jsonify({"success": False, "error": "Email already exists."}), 409

    return jsonify({"success": True, "message": "Email added successfully!"}), 200

@bp.route('/')
def landing_page():
    return render_template("homepage3.html")