from email_validator import validate_email, EmailNotValidError
from flask import jsonify
from disposable_email_domains import blocklist

BANNED_DOMAINS = {"test.com", "spam.com", "example.com", "fakeemail.com"}

def validate_user_email(email, existing_emails=()):
    if not isinstance(email, str) or not email:
        return False, "Please enter an email address."
    
    try: 
        valid = validate_email(email)
        email = valid.email
        domain = email.split('@')[1].lower()
    except EmailNotValidError as e:
        return False, str(e)
    
    if domain in blocklist or domain in BANNED_DOMAINS:
        return False, "Disposable or temporary email addresses are not allowed."
    
    if email in existing_emails:
        return False, "You are already subscribed."
    
    return True, email

def validate_meal_planner_input(data):
    errors={}

    required_fields = ['height_unit', 'weight_unit', 'goal_weight_unit', 'age', 'gender', 'height', 'weight', 'goal_weight', 'goal_weight_timeframe', 'current_activity_level', 'main_goal',
                       'food_choices', 'diet_approach', 'cuisine_preference', 'meals_per_day', 'cooking_confidence', 'your_schedule', 
                       'health_considerations', 'foods_to_avoid', 'must_have_foods', 'allergies', 'budget_comfort_level', 'food_shopping_style',
                       'breakfast', 'lunch', 'dinner', 'snack1', 'snack2']
    
    field_limits = {"allergies": 100, "foods_to_avoid": 100, "must_have_foods": 100, "breakfast": 200, "lunch": 200, "dinner": 200, "snack1": 200, "snack2": 200}

    for field in required_fields:
        if field not in data or data[field] in [None, "", [], {}]:
            errors[field] = f"{field.replace('_', ' ').capitalize()} is required."

    if 'age' in data:
        try:
            age = int(data['age'])
            if not (10 <= age <= 100):
                errors['age'] = "Age must be between 10 and 100."
        except (TypeError, ValueError, OverflowError):
            errors['age'] = "Age must be a valid integer."
    
    if 'goal_weight_timeframe' in data:
        try:
            months = int(data['goal_weight_timeframe'])
            if not (1 <= months <= 36):
                errors['goal_weight_timeframe'] = "Timeframe must be between 1 and 36 months."
        except (TypeError, ValueError, OverflowError):
            errors['goal_weight_timeframe'] = "Timeframe must be a valid integer."

    if 'height' in data and 'height_unit' in data:
        try:
            height = float(data['height'])
            unit = data['height_unit']
            if unit == "cm":
                if not (100 <= height <= 250):
                    errors['height'] = "Height should be between 100 and 250 cm."
            elif unit == "inches":
                if not (39 <= height <= 98):
                    errors['height'] = "Height should be between 39 and 98 inches."
            else:
                errors['height_unit'] = "Height unit must be either 'cm' or 'inches'."
        except (TypeError, ValueError, OverflowError):
            errors['height'] = "Height must be a number."
    
    if 'weight' in data and 'weight_unit' in data:
        try:
            weight = float(data['weight'])
            unit = data['weight_unit']
            if unit == "kg":
                if not (30 <= weight <= 150):
                    errors['weight'] = "Weight should be between 30 and 150 kg."
            elif unit == "lbs":
                if not (66 <= weight <= 330):
                    errors['weight'] = "Weight should be between 66 and 330 lbs."
            else:
                errors['weight_unit'] = "Weight unit must be either 'kg' or 'lbs'."
        except (TypeError, ValueError, OverflowError):
            errors['weight'] = "Weight must be a number."

    if 'goal_weight' in data and 'goal_weight_unit' in data:
        try:
            g_weight = float(data['goal_weight'])
            unit = data['goal_weight_unit']
            if unit == "kg":
                if not (30 <= g_weight <= 150):
                    errors['goal_weight'] = "Goal weight should be between 30 and 150 kg."
            elif unit == "lbs":
                if not (66 <= g_weight <= 330):
                    errors['goal_weight'] = "Goal weight should be between 66 and 330 lbs."
            else:
                errors['goal_weight_unit'] = "Goal weight unit must be either 'kg' or 'lbs'."
        except (TypeError, ValueError, OverflowError):
            errors['goal_weight'] = "Goal weight must be a number."

    for field, limit in field_limits.items():
        value = data.get(field, "")
        if not isinstance(value, str):
            errors[field] = "Enter text for this field."
            continue
        value = value.strip()
        if len(value) > limit:
            errors[field] = f"Field {field.replace('snack', 'snack ')} is too long. Please limit to {limit} characters."

    # Validate dropdowns
    ALLOWED_GENDERS = ['Male', 'Female']
    if data.get('gender') not in ALLOWED_GENDERS: 
        errors['gender'] = "Invalid gender option selected."

    ALLOWED_ACTIVITY_LEVEL = [
        'Sedentary (Little to no exercise)',
        'Lightly Active (Light exercise/sports 1-3 days/week)',
        'Moderately Active (Moderate exercise 3-5 days/week)',
        'Active (Hard exercise/sports 6-7 days/week)',
        'Very Active (Twice-daily training / physical job / athlete)'
    ]
    if data.get('current_activity_level') not in ALLOWED_ACTIVITY_LEVEL:
        errors['current_activity_level'] = "Invalid activity level selected."

    ALLOWED_MAIN_GOAL = [
        'Lose Fat / Weight Loss',
        'Build Muscle & Strength',
        'Maintain Weight',
        'Body Recomposition (Lose Fat + Build Muscle)',
        'Improve Health & Nutrition (No strict weight goal)',
        'Boost Energy / Feel Better',
        'Competition / Event Prep'
    ]
    if data.get('main_goal') not in ALLOWED_MAIN_GOAL:
        errors['main_goal'] = "Invalid main goal selected."

    ALLOWED_FOOD_CHOICES = [
        'No Preference',
        'Im a foodie - Love trying new cuisines and flavors',
        'Comfort food lover - Give me hearty, familiar meals',
        'Health-conscious - I read nutrition labels and care about ingredients',
        'Convenience seeker - Need quick, easy meal solutions',
        'Traditional eater - Stick to cultural/family recipes',
        'Adventurous - Always up for trying something new',
        'Picky eater - I know what I like and dont like',
        'Social eater - Food is about sharing and connecting'
    ]
    if data.get('food_choices') not in ALLOWED_FOOD_CHOICES:
        errors['food_choices'] = "Invalid food choice selected."

    ALLOWED_DIET_APPROACH = [
        'No preference - Im open to anything!', 
        'Halal - Following Islamic dietary laws',
        'Vegetarian - No meat, but dairy and eggs are fine',
        'Vegan - Plant-based only',
        'Pescatarian - Fish is okay, but no other meat',
        'Keto/Low-carb - Keeping carbs minimal',
        'Gluten-free - Avoiding wheat and gluten'
    ]
    if data.get('diet_approach') not in ALLOWED_DIET_APPROACH:
        errors['diet_approach'] = "Invalid diet approach selected."

    ALLOWED_CUISINE_PREFERENCE = [
        'No preference - Im open to anything!',
        'South Asian (Indian, Pakistani, Bangladeshi)',
        'Mediterranean (Greek, Italian, Middle Eastern)',
        'Western (American, European classics)',
        'East Asian (Chinese, Japanese, Thai, Korean)',
        'Mexican/Latin American',
        'African (Various regional cuisines)',
        'Fusion (Mix of different styles)'
    ]
    if data.get('cuisine_preference') not in ALLOWED_CUISINE_PREFERENCE:
        errors['cuisine_preference'] = "Invalid cuisine preference selected."

    ALLOWED_MEALS_PER_DAY = [
        '2 big meals - Breakfast and dinner',
        '3 traditional meals - Breakfast, lunch, dinner',
        '4 meals - 3 meals + 1 snack',
        '5+ small meals - Frequent eating throughout day'
    ]
    if data.get('meals_per_day') not in ALLOWED_MEALS_PER_DAY:
        errors['meals_per_day'] = "Invalid meals per day option selected."

    ALLOWED_COOKING_CONFIDENCE = [
        'Total beginner - Can barely boil water',
        'Basic skills - Can follow simple recipes',
        'Decent cook - Comfortable with most techniques',
        'Kitchen pro - Love cooking and experimenting'
    ]
    if data.get('cooking_confidence') not in ALLOWED_COOKING_CONFIDENCE:
        errors['cooking_confidence'] = "Invalid cooking confidence option selected."

    ALLOWED_SCHEDULE = [
        'No Limit - I have plenty of time for meal prep',
        'Super busy - Minimal time for meal prep',
        'Moderate schedule - Some time for cooking',
        'Flexible schedule - Can plan around meals',
        'Lots of free time - Meal prep can be a hobby'
    ]
    if data.get('your_schedule') not in ALLOWED_SCHEDULE:
        errors['your_schedule'] = "Invalid schedule option selected."

    ALLOWED_HEALTH_CONSIDERATIONS = [
        'None',
        'Diabetes (Type 1 or 2)',
        'High blood pressure',
        'High cholesterol',
        'Digestive issues (IBS, acid reflux, etc.)',
        'Thyroid conditions',
        'PCOS or hormonal issues',
        'Eating disorder recovery'
    ]
    if data.get('health_considerations') not in ALLOWED_HEALTH_CONSIDERATIONS:
        errors['health_considerations'] = "Invalid health consideration selected."

    ALLOWED_BUDGET = [
        'No limit',
        'Student budget - Need affordable options',
        'Moderate budget - Balance cost and quality',
        'Flexible budget - Quality over cost',
        'No budget concerns - Sky is the limit'
    ]
    if data.get('budget_comfort_level') not in ALLOWED_BUDGET:
        errors['budget_comfort_level'] = "Invalid budget comfort level selected."

    ALLOWED_FOOD_SHOPPING_STYLE = [
        'Mix of all - (Local markets, Supermarkets, Online)',
        'Local markets - Fresh, local ingredients',
        'Supermarkets - One-stop convenience shopping',
        'Online delivery - Everything delivered to door'
    ]
    if data.get('food_shopping_style') not in ALLOWED_FOOD_SHOPPING_STYLE:
        errors['food_shopping_style'] = "Invalid food shopping style selected."

    if errors:
        return {"success": False, "errors": errors}
    else:
        return {"success": True}
    
def validate_macro_calculator_input(data):
    errors = {}

    # Detect unit system
    metric = False
    if (
        ('height' in data and data.get('height_unit') == "cm") and
        ('weight' in data and data.get('weight_unit') == "kg") and
        ('goal_weight' in data and data.get('goal_weight_unit') == "kg")
    ):
        metric = True

    # Required fields
    if metric:
        required_fields = [
            'age', 'gender', 'height', 'height_unit', 'weight', 'weight_unit', 'goal_weight', 'goal_weight_unit', 'goal_weight_timeframe',
            'current_activity_level', 'main_goal'
        ]
    else:
        required_fields = [
            'age', 'gender', 'height', 'height_unit', 'weight', 'weight_unit', 'goal_weight', 'goal_weight_unit', 'goal_weight_timeframe',
            'current_activity_level', 'main_goal'
        ]

    for field in required_fields:
        if field not in data or data[field] in [None, "", [], {}]:
            errors[field] = f"{field.replace('_', ' ').capitalize()} is required."

    # Age
    if 'age' in data and data['age'] not in [None, "", [], {}]:
        try:
            age = int(data['age'])
            if not (10 <= age <= 100):
                errors['age'] = "Age must be between 10 and 100."
        except (TypeError, ValueError, OverflowError):
            errors['age'] = "Age must be a valid integer."

    # Timeframe
    if 'goal_weight_timeframe' in data and data['goal_weight_timeframe'] not in [None, "", [], {}]:
        try:
            months = int(data['goal_weight_timeframe'])
            if not (1 <= months <= 36):
                errors['goal_weight_timeframe'] = "Timeframe must be between 1 and 36 months."
        except (TypeError, ValueError, OverflowError):
            errors['goal_weight_timeframe'] = "Timeframe must be a valid integer."

    # Metric validation
    if metric:
        # Height
        if 'height' in data and data['height'] not in [None, "", [], {}]:
            try:
                h = float(data['height'])
                if not (100 <= h <= 250):
                    errors['height'] = "Height should be between 100 and 250 cm."
            except (TypeError, ValueError, OverflowError):
                errors['height'] = "Height must be a number."
        # Weight
        if 'weight' in data and data['weight'] not in [None, "", [], {}]:
            try:
                w = float(data['weight'])
                if not (30 <= w <= 150):
                    errors['weight'] = "Weight should be between 30 and 150 kg."
            except (TypeError, ValueError, OverflowError):
                errors['weight'] = "Weight must be a number."
        # Goal Weight
        if 'goal_weight' in data and data['goal_weight'] not in [None, "", [], {}]:
            try:
                gw = float(data['goal_weight'])
                if not (30 <= gw <= 150):
                    errors['goal_weight'] = "Goal weight should be between 30 and 150 kg."
            except (TypeError, ValueError, OverflowError):
                errors['goal_weight'] = "Goal weight must be a number."
    # US validation
    else:
        # Height
        if ('height' in data and data['height'] not in [None, "", [], {}]) or ('height' in data and data['height'] not in [None, "", [], {}]):
            try:
                h = float(data['height'])
                if not (100 <= h <= 250):
                    errors['height'] = "Height should be between 3ft 3in and 8ft 2in."
            except (TypeError, ValueError, OverflowError):
                errors['height'] = "Height must be a number."
        # Weight
        if 'weight' in data and data['weight'] not in [None, "", [], {}]:
            try:
                w = float(data['weight'])
                if not (30 <= w <= 150):
                    errors['weight'] = "Weight should be between 66 and 330 lbs."
            except (TypeError, ValueError, OverflowError):
                errors['weight'] = "Weight must be a number."
        # Goal Weight
        if 'goal_weight' in data and data['goal_weight'] not in [None, "", [], {}]:
            try:
                gw = float(data['goal_weight'])
                if not (30 <= gw <= 150):
                    errors['goal_weight'] = "Goal weight should be between 66 and 330 lbs."
            except (TypeError, ValueError, OverflowError):
                errors['goal_weight'] = "Goal weight must be a number."

    # Dropdowns
    ALLOWED_GENDERS = ['Male', 'Female', 'male', 'female']
    if data.get('gender') not in ALLOWED_GENDERS:
        errors['gender'] = "Invalid gender option selected."

    ALLOWED_ACTIVITY_LEVEL = [
        'Sedentary (Little to no exercise)',
        'Lightly Active (Light exercise/sports 1-3 days/week)',
        'Moderately Active (Moderate exercise 3-5 days/week)',
        'Active (Hard exercise/sports 6-7 days/week)',
        'Very Active (Twice-daily training / physical job / athlete)'
    ]
    if data.get('current_activity_level') not in ALLOWED_ACTIVITY_LEVEL:
        errors['current_activity_level'] = "Invalid activity level selected."

    ALLOWED_MAIN_GOAL = [
        'Lose Fat / Weight Loss',
        'Build Muscle & Strength',
        'Maintain Weight',
        'Body Recomposition (Lose Fat + Build Muscle)',
        'Improve Health & Nutrition (No strict weight goal)',
        'Boost Energy / Feel Better',
        'Competition / Event Prep'
    ]
    if data.get('main_goal') not in ALLOWED_MAIN_GOAL:
        errors['main_goal'] = "Invalid main goal selected."

    if errors:
        return {"success": False, "errors": errors}
    else:
        return {"success": True}
