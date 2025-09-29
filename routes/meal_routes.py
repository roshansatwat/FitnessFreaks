from flask import Blueprint, render_template, redirect, request, jsonify
from flask_cors import CORS, cross_origin
from dotenv import load_dotenv
from extensions import limiter
from utils.validations import validate_meal_planner_input
from utils.openai_api import call_openai
from utils.formatter import build_meal_plan_prompt 
from utils.ai_helpers import get_geolocation, calculate_macros  # Fixed import

load_dotenv()

bp = Blueprint('meal_routes', __name__)

@bp.route('/api/meal-planner', methods=['POST'])
@limiter.limit("1000 per day")
def generate_meal_plan():
    data = request.get_json()
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    location = get_geolocation(ip_address)
    data['country'] = location['country']
    result = validate_meal_planner_input(data)
    is_valid = result.get('success')
    errors_or_cleaned_data = result.get('errors') if not is_valid else result.get('data')

    # Convert timeframe in months from frontend
    months = int(data.get('goal_weight_timeframe', 0))
    timeframe_days = months * 30 if months > 0 else None

    try:
        target_macros = calculate_macros(
            int(data['age']),
            data['gender'],
            float(data.get('height')),
            data['height_unit'],
            float(data.get('weight')),
            data['weight_unit'],
            data['current_activity_level'],
            data['main_goal'],
            float(data.get('goal_weight')) if data.get('goal_weight') else None,
            timeframe_days
        )
    except Exception as e:
        print(f"{str(e)}")
        return jsonify({
            "success": False,
            "errors": {"macros": f"Error calculating macros: {str(e)}"}
        }), 400

    data['target_calories'] = target_macros.get('calories')
    data['target_protein'] = target_macros.get('protein_g')
    data['target_carbs'] = target_macros.get('carbs_g')
    data['target_fats'] = target_macros.get('fats_g')

    print(result, is_valid, errors_or_cleaned_data)
    if not is_valid:
        return jsonify({
            "success": False,
            "errors": errors_or_cleaned_data
        }), 400
    
    cleaned_data = data

    prompt = build_meal_plan_prompt(cleaned_data)
    print(f"Generated prompt: {prompt}")

    try:
        ai_response = call_openai(prompt)
        print(f"AI response: {ai_response}")
        import json
        import re
        try:
            # Try to extract the first {...} or [...] block from the response
            match = re.search(r'({[\s\S]*})|(\[[\s\S]*\])', ai_response)
            if match:
                plan_dict = json.loads(match.group(0))
            else:
                raise ValueError("No JSON object found in AI response.")
            print(f"Parsed AI response: {plan_dict}")
        except Exception as e:
            return jsonify({
                "success": False,
                "message": f"AI response could not be parsed: {str(e)}"
            }), 500
        return jsonify({
            "success": True,
            "message": "Meal plan generated successfully.",
            "response": plan_dict
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error generating meal plan: {str(e)}"
        }), 500


@bp.route('/tools/meal-planner', methods=['GET', 'POST'])
def meals_page():
    if request.method == 'POST':
        generate_meal_plan()
        return redirect('/tools/meal-planner')
    return render_template("meal_planner.html", active_page="meal-planner")

@bp.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({
        "success": False,
        "message": "Rate limit exceeded: You can only generate 3 meal plans per day."
    }), 429
