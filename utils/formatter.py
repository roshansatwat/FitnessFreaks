def build_meal_plan_prompt(cleaned_data: dict) -> str:
    return f"""
Country: {cleaned_data.get('country', 'Unknown')}
Age: {cleaned_data.get('age')}
Gender: {cleaned_data['gender']['label']}
Height: {cleaned_data.get('height')} {cleaned_data['height_unit']['value']}
Weight: {cleaned_data.get('weight')} {cleaned_data['weight_unit']['value']}
Goal Weight: {cleaned_data.get('goal_weight')} {cleaned_data['goal_weight_unit']['value']}
Goal Weight Timeframe: {cleaned_data['goal_weight_timeframe']} months
Current Activity Level: {cleaned_data['current_activity_level']['label']}
Main Goal: {cleaned_data['main_goal']['label']}
What drives your food choices: {cleaned_data['food_choices']['label']}
Diet Preference: {cleaned_data['diet_approach']['label']}
Cuisine Preference: {cleaned_data['cuisine_preference']['label']}
Meal Structure: {cleaned_data['meals_per_day']['label']}
Cooking Skills: {cleaned_data['cooking_confidence']['label']}
My Schedule: {cleaned_data['your_schedule']['label']}
Health Considerations: {cleaned_data['health_considerations']['label']}
Food I absolutely would not eat: {cleaned_data['foods_to_avoid']}
Food I must have: {cleaned_data['must_have_foods']}
Allergies or Restrictions: {cleaned_data['allergies']}
Budget Comfort Level: {cleaned_data['budget_comfort_level']['label']}
Food Shopping Style: {cleaned_data['food_shopping_style']['label']}
I eat this on a daily basis: 
Breakfast: {cleaned_data.get('breakfast')}
Lunch: {cleaned_data.get('lunch')}
Dinner: {cleaned_data.get('dinner')}
Snack 1: {cleaned_data.get('snack1')}
Snack 2: {cleaned_data.get('snack2')}
Targetted Macros:
Target Calories: {cleaned_data.get("target_calories")}
Target Protein: {cleaned_data.get("target_protein")}
Target Carbs: {cleaned_data.get("target_carbs")}
Target Fat: {cleaned_data.get("target_fats")}
""".strip()