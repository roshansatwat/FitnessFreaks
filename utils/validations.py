from email_validator import validate_email, EmailNotValidError
from flask import jsonify
from disposable_email_domains import blocklist

BANNED_DOMAINS = {"test.com", "spam.com", "example.com", "fakeemail.com"}

def validate_user_email(email, existing_emails=set()):
    if not email:
        return False, "Please enter an email address."
    
    try: 
        valid = validate_email(email)
        email = valid.email
        domain = email.split('@')[1].lower()
    except EmailNotValidError as e:
        return False, str(e)
    
    if domain in blocklist or domain in BANNED_DOMAINS:
        return False, "Dispoable or temporary email addresses are not allowed."
    
    if email in existing_emails:
        return False, "You are already subscribed."
    
    return True, email

def validate_meal_planner_input(data):
    errors={}

    required_fields = ['age', 'gender', 'height', 'weight', 'goal_weight', 'goal_weight_timeframe', 'current_activity_level', 'main_goal',
                       'food_choices', 'diet_approach', 'cuisine_preference', 'meals_per_day', 'cooking_confidence', 'your_schedule', 
                       'health_considerations', 'foods_to_avoid', 'must_have_foods', 'allergies', 'budget_comfort_level', 'food_shopping_style',
                       'breakfast', 'lunch', 'dinner', 'snack1', 'snack2']
    
    field_limits = {"allergies": 100, "breakfast": 200, "lunch": 200, "dinner": 200, "snack1": 200, "snack2": 200}

    for field in required_fields:
        if field not in data or data[field] in [None, "", [], {}]:
            errors[field] = f"{field.replace('_', ' ').capitalize()} is required."

    if 'age' in data:
        try:
            age = int(data['age'])
            if not (10 <= age <= 100):
                errors['age'] = "Age must be between 10 and 100."
        except:
            errors['age'] = "Age must be a valid integer."
    
    if 'goal_weight_timeframe' in data:
        try:
            months = int(data['goal_weight_timeframe'])
            if not (1 <= months <= 36):
                errors['goal_weight_timeframe'] = "Timeframe must be between 1 and 36 months."
        except:
            errors['goal_weight_timeframe'] = "Timeframe must be a valid integer."

    if 'height' in data and 'height_unit' in data:
        try:
            height = float(data['height'])
            unit = data['height_unit']['value']
            if unit == "cm":
                if not (100 <= height <= 250):
                    errors['height'] = "Height should be between 100 and 250 cm."
            elif unit == "inches":
                if not (39 <= height <= 98):
                    errors['height'] = "Height should be between 39 and 98 inches."
            else:
                errors['height_unit'] = "Height unit must be either 'cm' or 'inches'."
        except:
            errors['height'] = "Height must be a number."
    
    if 'weight' in data and 'weight_unit' in data:
        try:
            weight = float(data['weight'])
            unit = data['weight_unit']['value']
            if unit == "kg":
                if not (30 <= weight <= 150):
                    errors['weight'] = "Weight should be between 30 and 150 kg."
            elif unit == "lbs":
                if not (66 <= weight <= 330):
                    errors['weight'] = "Weight should be between 66 and 330 lbs."
            else:
                errors['weight_unit'] = "Weight unit must be either 'kg' or 'lbs'."
        except:
            errors['weight'] = "Weight must be a number."

    if 'goal_weight' in data and 'goal_weight_unit' in data:
        try:
            g_weight = float(data['goal_weight'])
            unit = data['goal_weight_unit']['value']
            if unit == "kg":
                if not (30 <= g_weight <= 150):
                    errors['goal_weight'] = "Goal weight should be between 30 and 150 kg."
            elif unit == "lbs":
                if not (66 <= g_weight <= 330):
                    errors['goal_weight'] = "Goal weight should be between 66 and 330 lbs."
            else:
                errors['goal_weight_unit'] = "Goal weight unit must be either 'kg' or 'lbs'."
        except:
            errors['goal_weight'] = "Goal weight must be a number."

    for field, limit in field_limits.items():
        value = data.get(field, "").strip()
        if len(value) > limit:
            errors.append(f"Field {field.replace('snack', 'snack ')} is too long. Please limit to {limit} characters.")

    # Validate dropdowns
    ALLOWED_GENDERS = ['male', 'female']
    if data['gender']['value'] not in ALLOWED_GENDERS:
        errors['gender'] = "Invalid gender option selected."

    ALLOWED_ACTIVITY_LEVEL = [
        'couch_potato', 'weekend_warrior', 'regular_gym_goer', 'fitness_enthusiast', 'athlete'
    ]
    if data['current_activity_level']['value'] not in ALLOWED_ACTIVITY_LEVEL:
        errors['current_activity_level'] = "Invalid activity level selected."

    ALLOWED_MAIN_GOAL = [
        'loose_weight', 'build_muscle', 'maintain_weight', 'body_recomposition', 'eat_healthier', 'boost_energy', 'get_competition_ready'
    ]
    if data['main_goal']['value'] not in ALLOWED_MAIN_GOAL:
        errors['main_goal'] = "Invalid main goal selected."

    ALLOWED_FOOD_CHOICES = [
        'no_preference_food_choices', 'foodie', 'comfort_food', 'health_conscious', 'convenience_seeker',
        'tradational_eater', 'adventurous', 'picky_eater', 'social_eater'
    ]
    if data['food_choices']['value'] not in ALLOWED_FOOD_CHOICES:
        errors['food_choices'] = "Invalid food choice selected."

    ALLOWED_DIET_APPROACH = [
        'no_restrictions', 'halal', 'vegatarian', 'vegan', 'pescatarian', 'keto', 'gluten_free'
    ]
    if data['diet_approach']['value'] not in ALLOWED_DIET_APPROACH:
        errors['diet_approach'] = "Invalid diet approach selected."

    ALLOWED_CUISINE_PREFERENCE = [
        'no-preference', 'south_asian', 'mediterranean', 'western', 'east_asian', 'mexican_american', 'african', 'fusion'
    ]
    if data['cuisine_preference']['value'] not in ALLOWED_CUISINE_PREFERENCE:
        errors['cuisine_preference'] = "Invalid cuisine preference selected."

    ALLOWED_MEALS_PER_DAY = ['2', '3', '4', '5']
    if data['meals_per_day']['value'] not in ALLOWED_MEALS_PER_DAY:
        errors['meals_per_day'] = "Invalid meals per day option selected."

    ALLOWED_COOKING_CONFIDENCE = ['beginner', 'basic', 'decent', 'kitchen_pro']
    if data['cooking_confidence']['value'] not in ALLOWED_COOKING_CONFIDENCE:
        errors['cooking_confidence'] = "Invalid cooking confidence option selected."

    ALLOWED_SCHEDULE = ['super_busy', 'moderate_schedule', 'flexible_schedule', 'free_time']
    if data['your_schedule']['value'] not in ALLOWED_SCHEDULE:
        errors['your_schedule'] = "Invalid schedule option selected."

    ALLOWED_HEALTH_CONSIDERATIONS = [
        'none', 'diabetes', 'high_blood_pressure', 'high_cholesterol', 'digestive_issues', 'thyroid_conditions', 'pcos', 'eating_disorder'
    ]
    if data['health_considerations']['value'] not in ALLOWED_HEALTH_CONSIDERATIONS:
        errors['health_considerations'] = "Invalid health consideration selected."

    ALLOWED_BUDGET = ['nolimit', 'student_budget', 'moderate_budget', 'flexible_budget', 'no_concern']
    if data['budget_comfort_level']['value'] not in ALLOWED_BUDGET:
        errors['budget_comfort_level'] = "Invalid budget comfort level selected."

    ALLOWED_FOOD_SHOPPING_STYLE = ['mix', 'local_markets', 'supermarkets', 'online']
    if data['food_shopping_style']['value'] not in ALLOWED_FOOD_SHOPPING_STYLE:
        errors['food_shopping_style'] = "Invalid food shopping style selected."

    if errors:
        return {"success": False, "errors": errors}
    else:
        return {"success": True}