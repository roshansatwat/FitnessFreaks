<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="static/logo/satiora-logo-white-sm.png">
    <img src="static/logo/satiora-logo-black-sm.png" alt="Satiora" width="320">
  </picture>
</p>

Eating healthily is getting harder. In the UK, 7.2 million households struggle to afford healthy meals ([Food Foundation](https://foodfoundation.org.uk/news/why-healthy-and-affordable-diets-are-out-reach-many)), and healthy food costs about twice as much per calorie as less healthy food ([Broken Plate 2025](https://foodfoundation.org.uk/publication/broken-plate-2025)). Most meal plans online are generic and ignore your budget, where you live and what you actually like to eat.

Satiora works out your daily calorie and macro targets from your body stats and goal, then uses AI to build a meal plan around your budget, location and food preferences. It's free, needs no sign-up, and has had 10+ real users so far.

Built with Python, Flask, PostgreSQL and the OpenAI API.

## Features

- **AI meal planner:** turns your targets, budget, cuisine and dietary needs into a full day of meals with ingredients and macros.
- **Macro calculator:** Mifflin-St Jeor BMR, activity multipliers and goal-based targets, with safety floors on calories, carbs and fat.
- **BMI and body fat calculators:** BMI with WHO categories, and body fat using the US Navy formulas, in metric or US units.
- **Blog and free home workout guide.**

## Run it locally

With Python 3.11 or 3.12 installed, run these commands from the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run
```

Open http://127.0.0.1:5000 and choose the macro calculator. Try switching between metric and US units to see how the form handles measurements. The calculators work independently of the newsletter database and meal planning service.

## How the app fits together

- [Macro calculator](routes/macro_calculator_routes.py) validates a form submission and returns daily calorie and macro estimates.
- [Calculation logic](utils/ai_helpers.py) converts measurements, estimates energy expenditure and applies the selected goal.
- [Meal planner](routes/meal_routes.py) combines the estimates with dietary preferences and formats the AI response for the results page.
- [Templates](templates/) contain the Jinja pages and browser interactions. Shared styles and newsletter JavaScript live in [static](static/).

## Configuration

Newsletter and program signups use PostgreSQL. Set `PG_DATABASE_URL` and provision a `subscribers` table with a unique `email` column and text columns for `country`, `city` and `timezone`. Location lookup uses ipapi.co. The meal planner sends submitted preferences and health considerations to the configured OpenAI assistant and requires `OPENAI_API_KEY` and `OPENAI_ASSISTANT_ID`. Use fictional inputs when demonstrating it. Set `SECRET_KEY` for Flask sessions and `SITE_URL` for the public URL used in canonical and sharing links. Local settings can be placed in an ignored `.env` file.
