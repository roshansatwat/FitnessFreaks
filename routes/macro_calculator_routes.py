from flask import Blueprint, request, jsonify, render_template
from utils.ai_helpers import calculate_macros
from utils.validations import validate_macro_calculator_input

bp = Blueprint('macro_calculator_routes', __name__)

@bp.route('/tools/macro-calculator')
def macro_calculator_page():
    return render_template('macro-calculator.html', active_page='macro-calculator')

@bp.route('/api/macro-calculator', methods=['POST'])
def macro_calculator_api():
    data = request.get_json()
    print(data)

    # Validate input
    validation = validate_macro_calculator_input(data)
    if not validation.get("success"):
        print("Validation errors:", validation.get("errors"))
        return jsonify(success=False, errors=validation.get("errors")), 400
    
    # Convert months to days for macro calculation
    months = int(data.get('goal_weight_timeframe', 0))
    timeframe_days = months * 30 if months > 0 else None

    try:
        macros = calculate_macros(
            age=int(data['age']),
            gender=data['gender'],
            height=float(data['height']),
            height_unit=data['height_unit'],
            weight=float(data['weight']),
            weight_unit=data['weight_unit'],
            current_activity_level=data['current_activity_level'],
            main_goal=data['main_goal'],
            goal_weight=float(data.get('goal_weight')) if data.get('goal_weight') else None,
            timeframe_days=timeframe_days
        )
        return jsonify(success=True, macros=macros)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 400