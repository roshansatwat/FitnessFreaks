import requests 

def get_geolocation(ip_address):
    try:
        response = requests.get(f"https://ipapi.co/{ip_address}/json/")
        if response.status_code == 200:
            data = response.json()
            return {
                "country": data.get("country_name"),
                "city": data.get("city")
            }
    except:
        pass
    return {"country": "Unknown", "city": "Unknown"}

def calculate_macros(age, gender, height, height_unit, weight, weight_unit, current_activity_level, main_goal):
    # Unit conversion
    height_cm = height * 2.54 if height_unit == "in" else height
    weight_kg = weight * 0.453592 if weight_unit == "lb" else weight

    # BMR using Mifflin-St Jeor formula
    if gender.lower() == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    # Activity factor lookup
    activity_factors = {
        "Couch Potato (Little to no exercise)": 1.2,
        "Weekend Warrior (Exercise 1-2 times per week)": 1.375,
        "Regular Gym-Goer (3-4 times per week)": 1.55,
        "Fitness Enthusiast (5+ times per week)": 1.725,
        "Athlete/Very Active (Daily intense training)": 1.9
    }
    activity_factor = activity_factors.get(current_activity_level.lower(), 1.2)
    tdee = bmr * activity_factor

    # Goal-based adjustments
    goals_config = {
        "loose_weight":         {"cal_mult": 0.80, "protein_ratio": 2.0, "fat_ratio": 0.25},
        "build_muscle":         {"cal_mult": 1.10, "protein_ratio": 2.2, "fat_ratio": 0.30},
        "maintain_weight":      {"cal_mult": 1.00, "protein_ratio": 1.6, "fat_ratio": 0.25},
        "body_recomposition":   {"cal_mult": 0.95, "protein_ratio": 2.3, "fat_ratio": 0.30},
        "eat_healthier":        {"cal_mult": 1.00, "protein_ratio": 1.5, "fat_ratio": 0.25},
        "boost_energy":         {"cal_mult": 1.05, "protein_ratio": 1.6, "fat_ratio": 0.25},
        "get_competition_ready":{"cal_mult": 0.75, "protein_ratio": 2.5, "fat_ratio": 0.25}
    }

    config = goals_config.get(main_goal.lower(), goals_config["maintain_weight"])
    calories = tdee * config["cal_mult"]
    protein = weight_kg * config["protein_ratio"]
    fat = (calories * config["fat_ratio"]) / 9
    carbs = (calories - (protein * 4 + fat * 9)) / 4

    return {
        "calories": round(calories),
        "target_protein": round(protein),
        "target_carbs": round(carbs),
        "target_fats": round(fat)
    }