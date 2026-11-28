from flask import Blueprint, render_template, redirect, request, jsonify
from flask_cors import CORS, cross_origin
from dotenv import load_dotenv
from extensions import limiter
from utils.validations import validate_meal_planner_input
from utils.openai_api import call_openai
from utils.formatter import build_meal_plan_prompt 
from utils.ai_helpers import get_geolocation, calculate_macros

load_dotenv()

bp = Blueprint('meal_routes', __name__)

@bp.route('/api/meal-planner', methods=['POST'])
@limiter.limit("1000 per day")
def generate_meal_plan():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify(success=False, message="Expected a JSON object."), 400
    validation = validate_meal_planner_input(data)
    if not validation["success"]:
        return jsonify(success=False, errors=validation["errors"]), 400
    data["country"] = get_geolocation(request.remote_addr)["country"]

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
            float(data['goal_weight']) * (0.453592 if data['goal_weight_unit'] == 'lbs' else 1),
            timeframe_days
        )
    except Exception as e:

        return jsonify({
            "success": False,
            "errors": {"macros": f"Error calculating macros: {str(e)}"}
        }), 400

    data['target_calories'] = target_macros.get('calories')
    data['target_protein'] = target_macros.get('protein_g')
    data['target_carbs'] = target_macros.get('carbs_g')
    data['target_fats'] = target_macros.get('fats_g')

    prompt = build_meal_plan_prompt(data)


    try:
        ai_response = call_openai(prompt)

        import json
        import re
        try:
            # Try to extract the first {...} or [...] block from the response
            match = re.search(r'({[\s\S]*})|(\[[\s\S]*\])', ai_response)
            if match:
                plan_dict = json.loads(match.group(0))
            else:
                raise ValueError("No JSON object found in AI response.")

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
        "message": "Rate limit exceeded: You can only generate 1000 meal plans per day."
    }), 429
