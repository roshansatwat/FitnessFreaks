from flask import Blueprint, request, jsonify, render_template
from utils.ai_helpers import calculate_macros

bp = Blueprint('macro_calculator_routes', __name__)

@bp.route('/tools/macro-calculator')
def macro_calculator_page():
    return render_template('macro-calculator.html', active_page='macro-calculator')

@bp.route('/api/macro-calculator', methods=['POST'])
def macro_calculator_api():
    data = request.get_json()
    try:
        macros = calculate_macros(
            age=int(data['age']),
            gender=data['gender'],
            height=float(data['height']),
            height_unit=data['height_unit'],
            weight=float(data['weight']),
            weight_unit=data['weight_unit'],
            current_activity_level=data['current_activity_level'],
            main_goal=data['main_goal']
        )
        return jsonify(success=True, macros=macros)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 400