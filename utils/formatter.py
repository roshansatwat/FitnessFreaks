def build_meal_plan_prompt(cleaned_data: dict) -> str:
    return f"""
<country>: {cleaned_data.get('country', 'Unknown')}
<age>: {cleaned_data.get('age')}
<gender>: {cleaned_data['gender']}
<height>: {cleaned_data.get('height')} {cleaned_data['height_unit']}
<weight>: {cleaned_data.get('weight')} {cleaned_data['weight_unit']}
<goal_weight>: {cleaned_data.get('goal_weight')} {cleaned_data['goal_weight_unit']}
<goal_timeframe>: {cleaned_data['goal_weight_timeframe']} months
<activity_level>: {cleaned_data['current_activity_level']}
<main_goal>: {cleaned_data['main_goal']}
<food_choices>: {cleaned_data['food_choices']}
<diet_preference>: {cleaned_data['diet_approach']}
<cuisine_preference>: {cleaned_data['cuisine_preference']}
<meals_per_day>: {cleaned_data['meals_per_day']}
<cooking_skill>: {cleaned_data['cooking_confidence']}
<prep_time>: {cleaned_data['your_schedule']}
<medical_conditions>: {cleaned_data['health_considerations']}
<foods_to_avoid>: {cleaned_data['foods_to_avoid']}
<must_have_foods>: {cleaned_data['must_have_foods']}
<allergies>: {cleaned_data['allergies']}
<budget>: {cleaned_data['budget_comfort_level']}
<food_sourcing>: {cleaned_data['food_shopping_style']}
I eat this on a daily basis: 
Breakfast: {cleaned_data.get('breakfast')}
Lunch: {cleaned_data.get('lunch')}
Dinner: {cleaned_data.get('dinner')}
Snack 1: {cleaned_data.get('snack1')}
Snack 2: {cleaned_data.get('snack2')}
Targetted Macros:
<target_calories>: {cleaned_data.get("target_calories")}
<target_protein>: {cleaned_data.get("target_protein")}
<target_carbs>: {cleaned_data.get("target_carbs")}
<target_fat>: {cleaned_data.get("target_fats")}
""".strip()