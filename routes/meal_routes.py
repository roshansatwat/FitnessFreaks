from flask import Blueprint, render_template, redirect, request, jsonify
from flask_cors import CORS, cross_origin
from dotenv import load_dotenv
from utils.validations import validate_meal_planner_input
from utils.openai_api import call_openai
from utils.formatter import build_meal_plan_prompt 
from utils.ai_helpers import get_geolocation, calculate_macros  # Fixed import

load_dotenv()

allowed_origins=[
    "http://127.0.0.1:5000"
]

bp = Blueprint('meal_routes', __name__)

@bp.route('/api/meal-planner', methods=['POST'])
@cross_origin(origins=allowed_origins)
def generate_meal_plan():
    data = request.get_json()
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    location = get_geolocation(ip_address)
    data['country'] = location['country']

    result = validate_meal_planner_input(data)
    is_valid = result.get('success')
    errors_or_cleaned_data = result.get('errors') if not is_valid else result.get('data')

    print(is_valid, data, errors_or_cleaned_data)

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
        )
    except Exception as e:
        return jsonify({
            "success": False,
            "errors": {"macros": f"Error calculating macros: {str(e)}"}
        }), 400

    data['target_calories'] = target_macros.get('calories')
    data['target_protein'] = target_macros.get('target_protein')
    data['target_carbs'] = target_macros.get('target_carbs')
    data['target_fats'] = target_macros.get('target_fats')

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
        ai_response = """
{
  "day": 1,
  "meals": [
    {
      "time": "Breakfast",
      "name": "Masala Omelette & Chai",
      "ingredients": {
        "Masala Omelette": [
          "Eggs, whole - 3",
          "Egg whites - 3",
          "Onion, chopped - 50g",
          "Tomato, chopped - 50g",
          "Green chili, chopped - 1",
          "Coriander leaves - 2 tbsp",
          "Salt - to taste",
          "Black pepper - to taste",
          "Olive oil - 1 tsp"
        ],
        "Chai": [
          "Water - 1 cup",
          "Tea leaves - 1 tsp",
          "Milk - 50 ml",
          "Cardamom - 1 pod",
          "Sugar - 1 tsp"
        ]
      },
      "macros": {
        "calories": 453,
        "protein_g": 36,
        "carbs_g": 31,
        "fat_g": 20
      },
      "foods_to_avoid": ["Sugary cereals", "Pastries", "High-fat dairy"],
      "summary": "Balanced, flavorful meals tailored to a busy, health-focused lifestyle. Quick prep, simple ingredients, and aligned with weight goals.",
      "why_this_meal": [
        "High in protein for muscle repair",
        "Low in carbs, aids fat loss",
        "Comforting start with chai"
      ]
    },
    {
      "time": "Lunch",
      "name": "Grilled Chicken Tikka & Brown Rice",
      "ingredients": {
        "Chicken Tikka": [
          "Chicken breast - 200g",
          "Yogurt - 50g",
          "Ginger-garlic paste - 1 tbsp",
          "Red chili powder - 1 tsp",
          "Turmeric - 1/2 tsp",
          "Cumin powder - 1 tsp",
          "Salt - to taste",
          "Lemon juice - 1 tbsp",
          "Oil - 1 tsp"
        ],
        "Brown Rice": [
          "Brown rice - 100g",
          "Water - 200 ml",
          "Salt - to taste"
        ]
      },
      "macros": {
        "calories": 715,
        "protein_g": 60,
        "carbs_g": 82,
        "fat_g": 18
      },
      "foods_to_avoid": ["Fried foods", "Sugary drinks", "High-fat sauces"],
      "summary": "Flavorful chicken tikka with nutritious brown rice.",
      "why_this_meal": [
        "High protein for muscle growth",
        "Complex carbs for sustained energy",
        "Spicy and flavorful"
      ]
    },
    {
      "time": "Dinner",
      "name": "Beef Kebab Wrap with Salad",
      "ingredients": {
        "Beef Kebab": [
          "Lean ground beef - 150g",
          "Onion, minced - 30g",
          "Garlic, minced - 1 clove",
          "Garam masala - 1 tsp",
          "Coriander powder - 1 tsp",
          "Salt - to taste",
          "Olive oil - 1 tsp"
        ],
        "Wrap": [
          "Whole wheat tortilla - 1",
          "Lettuce - 30g",
          "Tomato slices - 3",
          "Cucumber slices - 30g",
          "Mint yogurt sauce - 2 tbsp"
        ]
      },
      "macros": {
        "calories": 760,
        "protein_g": 50,
        "carbs_g": 95,
        "fat_g": 26
      },
      "foods_to_avoid": ["Creamy sauces", "Refined breads", "High-fat cuts"],
      "summary": "Hearty beef wrap with fresh salad.",
      "why_this_meal": [
        "Balanced macros for dinner",
        "Rich in protein and fiber",
        "Easy to prepare and filling"
      ]
    }
  ],
  "totals": {
    "calories": 1928,
    "protein_g": 146,
    "carbs_g": 208,
    "fat_g": 64
  }
}
"""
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
