from flask import Blueprint, render_template, redirect, request, jsonify
from flask_cors import CORS, cross_origin
from dotenv import load_dotenv
import os
from utils.validations import validate_meal_planner_input

load_dotenv()

allowed_origins=[
    "http://127.0.0.1:5000"
]

bp = Blueprint('meal_routes', __name__)

@bp.route('/api/meal-planner', methods=['POST'])
@cross_origin(origins=allowed_origins)
def generate_meal_plan():
    data = request.get_json()

    # Step 1: Validate input
    is_valid, errors_or_cleaned_data = validate_meal_planner_input(data)

    if not is_valid:
        return jsonify({
            "success": False,
            "errors": errors_or_cleaned_data
        }), 400

    cleaned_data = errors_or_cleaned_data

    # Step 2: (To be done) Send cleaned_data to OpenAI API
    # prompt = build_prompt(cleaned_data)
    # response = call_openai(prompt)

    # Step 3: (For now, just return the cleaned data for testing)
    return jsonify({
        "success": True,
        "message": "Validation successful. Meal plan generation to be implemented.",
        "data": cleaned_data
    }), 200

@bp.route('/meal', methods=['GET', 'POST'])
def meals_page():
    if request.method == 'POST':
        generate_meal_plan()
        return redirect('/meal')
    return render_template("meal_planner.html")
