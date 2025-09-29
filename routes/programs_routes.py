from flask import Blueprint, render_template, redirect, request, jsonify, url_for
from utils.validations import validate_user_email
from utils.database import get_all_emails, add_subscriber
from utils.ai_helpers import get_geolocation

bp = Blueprint('programs_routes', __name__)

@bp.route("/api/programs", methods=["POST"])
def collect_email():
    data = request.get_json()
    email = data.get('email') if data else None
    timezone = data.get('timezone') if data else None

    existing_emails = set(get_all_emails())

    # Validate email
    if not email or not validate_user_email(email):
        return jsonify({"error": "Invalid email format."}), 400

    download_url = url_for('static', filename='programs/Home-Course.pdf', _external=True)

    # Duplicate email → allow download, skip storing
    if email in existing_emails:
        return jsonify({
            "success": True,
            "message": "Thanks for subscribing 😄",
            "download_url": download_url
        }), 200

    # New email → collect location + store
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    location = get_geolocation(ip_address)
    add_subscriber(email, location.get('country'), location.get('city'), timezone)

    return jsonify({
        "success": True,
        "message": "Thanks for subscribing 😄",
        "download_url": download_url
    }), 200


@bp.route("/programs", methods=["GET", "POST"])
def programs():
    return render_template("programs.html", active_page="programs")