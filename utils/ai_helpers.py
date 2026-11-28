import requests 
from typing import Optional, Dict, Any

def get_geolocation(ip_address):
    try:
        response = requests.get(f"https://ipapi.co/{ip_address}/json/", timeout=3)
        if response.status_code == 200:
            data = response.json()
            return {
                "country": data.get("country_name"),
                "city": data.get("city")
            }
    except (requests.RequestException, ValueError):
        pass
    return {"country": "Unknown", "city": "Unknown"}

ACTIVITY_OPTIONS = [
    ("Sedentary (Little to no exercise)"),            # 1.2
    ("Lightly Active (Light exercise/sports 1-3 days/week)"),  # 1.375
    ("Moderately Active (Moderate exercise 3-5 days/week)"), # 1.55
    ("Active (Hard exercise/sports 6-7 days/week)"),     # 1.725
    ("Very Active (Twice-daily training / physical job / athlete)"), # 1.9
]

GOAL_OPTIONS = [
    ("Lose Fat / Weight Loss"),
    ("Build Muscle & Strength"),
    ("Maintain Weight"),
    ("Body Recomposition (Lose fat + Build muscle)"),
    ("Improve Health & Nutrition (No strict weight goal)"),
    ("Boost Energy / Feel Better"),
    ("Competition / Event Prep"),
]

_ACTIVITY_MULTIPLIERS = {
    "Sedentary (Little to no exercise)": 1.20,
    "Lightly Active (Light exercise/sports 1-3 days/week)": 1.375,
    "Moderately Active (Moderate exercise 3-5 days/week)": 1.55,
    "Active (Hard exercise/sports 6-7 days/week)": 1.725,
    "Very Active (Twice-daily training / physical job / athlete)": 1.90,
}

# Default goal configs. These provide sensible defaults; if a goal_weight+timeframe is provided
# the calculation will try to use that daily change (and clamp it to safe bounds).
_GOALS_CONFIG = {
    "Lose Fat / Weight Loss": {
        "default_cal_mult": 0.80,       # 20% deficit is solid
        "protein_per_kg": 1.8,          # slightly higher to preserve lean mass during deficit
        "fat_pct": 0.25,
    },
    "Build Muscle & Strength": {
        "default_cal_mult": 1.10,       # small surplus
        "protein_per_kg": 2,          # 1.6–2.2 is supported, but 1.6–1.8 is plenty in surplus
        "fat_pct": 0.25,
    },
    "Maintain Weight": {
        "default_cal_mult": 1.00,
        "protein_per_kg": 1.8,          # bump slightly from 1.4 → 1.6 for general gym-goers
        "fat_pct": 0.25,
    },
    "Body Recomposition (Lose fat + Build muscle)": {
        "default_cal_mult": 0.95,       # slight deficit
        "protein_per_kg": 2.0,          # high protein is crucial here
        "fat_pct": 0.25,
    },
    "Improve Health & Nutrition (No strict weight goal)": {
        "default_cal_mult": 1.00,
        "protein_per_kg": 1.3,          # don’t need bodybuilding levels, keep it sustainable
        "fat_pct": 0.30,                # slightly higher fats for general health
    },
    "Boost Energy / Feel Better": {
        "default_cal_mult": 1.05,
        "protein_per_kg": 1.5,          # middle ground, flexible
        "fat_pct": 0.30,
    },
    "Competition / Event Prep": {
        "default_cal_mult": 0.85,       # aggressive cut
        "protein_per_kg": 2.2,          # max range to protect muscle in deep deficit
        "fat_pct": 0.20,
    }
}

# Minimum practical calories floor by sex — these are conservative safety minimums.
_MIN_CALORIES = {"male": 1500, "female": 1200}

# Energy-per-kg conversion used when user provides goal weight and timeframe
_KCAL_PER_KG = 7700


# ---------- Helper rounding utility ----------
def _round_int(x: float, step: int = 1) -> int:
    """Round to nearest step (default 1)."""
    return int(round(x / step) * step)


def _map_activity_level(activity_input: str) -> str:
    activity_input = activity_input.strip().lower().replace(',', '-').replace('  ', ' ')
    # Try exact match first
    for key in _ACTIVITY_MULTIPLIERS.keys():
        if activity_input == key.lower():
            return key
    # Try normalized substring match
    for key in _ACTIVITY_MULTIPLIERS.keys():
        key_norm = key.lower().replace(',', '-').replace('  ', ' ')
        if activity_input in key_norm or key_norm in activity_input:
            return key
    # Try short codes
    short_map = {
        "sedentary": "Sedentary (Little to no exercise)",
        "lightly active": "Lightly Active (Light exercise/sports 1-3 days/week)",
        "moderately active": "Moderately Active (Moderate exercise 3-5 days/week)",
        "active": "Active (Hard exercise/sports 6-7 days/week)",
        "very active": "Very Active (Twice-daily training / physical job / athlete)",
    }
    for short, full in short_map.items():
        if short in activity_input:
            return full
    return "Sedentary (Little to no exercise)"

def _map_goal(main_goal_input: str) -> str:
    main_goal_input = main_goal_input.strip().lower()
    for key in _GOALS_CONFIG.keys():
        if main_goal_input in key.lower():
            return key
    return "Maintain Weight"

# ---------- Main function ----------
def calculate_macros(
    age: int,
    gender: str,
    height: float,
    height_unit: str,
    weight: float,
    weight_unit: str,
    current_activity_level: str,
    main_goal: str,
    goal_weight: Optional[float] = None,
    timeframe_days: Optional[int] = None,
    body_fat_pct: Optional[float] = None,
    prefer_protein_from_lbm: bool = False,
) -> Dict[str, Any]:
    
    """Calculate calories and macros.

    Parameters
    - height_unit: 'cm' or 'in'
    - weight_unit: 'kg' or 'lb'
    - current_activity_level: one of activity option ids (e.g. 'sedentary', 'light', 'moderate', 'active', 'very_active')
    - main_goal: one of goal option ids (e.g. 'lose_weight', 'body_recomposition', ...)
    - goal_weight and timeframe_days: optional. If provided, the function will compute the daily kcal change
      needed to reach goal in given timeframe and use it if it is within safe limits; otherwise it will clamp.

    Returns a dict containing calories, protein_g, fats_g, carbs_g, and explanatory notes.
    """

    notes = []

    # --- Unit conversions ---
    height_cm = height * 2.54 if height_unit in ("in", "inches") else height
    weight_kg = weight * 0.453592 if weight_unit in ("lb", "lbs") else weight

    # --- BMR (Mifflin-St Jeor) ---
    sex = gender.lower()
    if sex == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    # --- Activity multiplier ---
    activity_key = _map_activity_level(current_activity_level)
    activity_multiplier = _ACTIVITY_MULTIPLIERS.get(activity_key, 1.2)
    tdee = bmr * activity_multiplier

    # --- Safe deficit cap ---
    max_deficit = min(0.25 * tdee, 1000)  # do not exceed 25% TDEE or 1000 kcal/day

    # --- Determine calorie target: prefer explicit goal/timeframe if provided ---
    used_daily_change = None
    clamped = False

    if goal_weight is not None and timeframe_days is not None and timeframe_days > 0:
        total_kcal_change = (goal_weight - weight_kg) * _KCAL_PER_KG
        daily_change = total_kcal_change / timeframe_days
        # If user requests muscle gain, daily_change will be positive
        if daily_change < -max_deficit:
            daily_change = -max_deficit
            clamped = True
            notes.append(f"Daily calorie change was clamped to safe max deficit of {int(max_deficit)} kcal/day.")
        used_daily_change = daily_change
        calories = tdee + daily_change
    else:
        # Fallback to default percentage-based multiplier per goal
        goal_key = _map_goal(main_goal)
        cfg = _GOALS_CONFIG.get(goal_key, _GOALS_CONFIG["Maintain Weight"])
        calories = tdee * cfg["default_cal_mult"]

    # --- Enforce minimum calories ---
    min_cal = _MIN_CALORIES.get(sex, 1200)
    if calories < min_cal:
        notes.append(f"Calories were increased to minimum safe level ({min_cal} kcal).")
        calories = min_cal

    # --- Choose protein per kg ---
    goal_key = _map_goal(main_goal)
    cfg = _GOALS_CONFIG.get(goal_key, _GOALS_CONFIG["Maintain Weight"])
    protein_per_kg = cfg["protein_per_kg"]
    # If recomposition or competition and body_fat_pct is provided, we can use LBM
    if prefer_protein_from_lbm and body_fat_pct is not None:
        lbm = weight_kg * (1 - body_fat_pct / 100)
        protein_g = lbm * protein_per_kg
        notes.append("Protein calculated from lean body mass (body_fat_pct provided).")
    else:
        protein_g = weight_kg * protein_per_kg

    protein_kcal = protein_g * 4

    # --- Fat based on percentage ---
    fat_pct = cfg.get("fat_pct", 0.25)
    fat_kcal = calories * fat_pct
    fat_g = fat_kcal / 9

    # --- Carbs fill the remainder ---
    carb_kcal = calories - (protein_kcal + fat_kcal)
    carb_g = carb_kcal / 4

    # Practical adjustments: avoid negative or extremely low carbs; enforce small minimums
    MIN_CARBS_G = 30
    MIN_FAT_G = 15

    if carb_g < MIN_CARBS_G:
        # try reducing fat first to free calories for carbs
        deficit_kcal_needed = (MIN_CARBS_G - max(carb_g, 0)) * 4
        reducible_fat_kcal = max(0, fat_kcal - (MIN_FAT_G * 9))
        take_from_fat = min(reducible_fat_kcal, deficit_kcal_needed)
        fat_kcal -= take_from_fat
        fat_g = fat_kcal / 9
        carb_kcal += take_from_fat
        carb_g = carb_kcal / 4
        notes.append("Adjusted fat down to allow a minimum practical carb intake.")

    # If carbs still negative or fat too low, as a last resort allow protein to be lowered slightly (not ideal)
    if carb_g < 0:
        deficit_kcal_needed = -carb_kcal
        reducible_protein_kcal = max(0, protein_kcal - (0.8 * weight_kg * 4))  # keep at least 0.8g/kg
        take_from_protein = min(reducible_protein_kcal, deficit_kcal_needed)
        protein_kcal -= take_from_protein
        protein_g = protein_kcal / 4
        carb_kcal += take_from_protein
        carb_g = carb_kcal / 4
        notes.append("Lowered protein slightly to avoid negative carbs (edge case).")

    # Final rounding
    calories_rounded = _round_int(calories, 10)
    protein_rounded = _round_int(protein_g, 1)
    fat_rounded = _round_int(fat_g, 1)
    carbs_rounded = _round_int(max(0, carb_g), 1)

    # Summary notes for user clarity
    if used_daily_change is not None and not clamped:
        notes.append(f"Using goal/timeframe-derived daily change of {int(used_daily_change)} kcal/day.")
    elif used_daily_change is None:
        notes.append(f"Using goal default calorie multiplier: {cfg['default_cal_mult']*100:.0f}% of TDEE.")

    result = {
        "bmr": round(bmr, 2),
        "tdee": round(tdee, 2),
        "calories": calories_rounded,
        "protein_g": protein_rounded,
        "fats_g": fat_rounded,
        "carbs_g": carbs_rounded,
        "notes": notes,
    }


    return result
