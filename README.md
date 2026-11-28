# FitnessFreaks

FitnessFreaks is a Flask web app for comparing fitness estimates and building a meal plan around food preferences, budget and activity level. The macro calculator runs in Python. The meal planner uses its calorie and macronutrient estimates as inputs to an OpenAI assistant.

## Try the calculators locally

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
- [Meal planner](routes/meal_routes.py) combines the estimates with dietary preferences and formats the assistant response for the results page.
- [Templates](templates/) contain the Jinja pages and browser interactions. Shared styles and newsletter JavaScript live in [static](static/).

## Optional integrations

Newsletter and program signups use PostgreSQL. Set `PG_DATABASE_URL` and provision a `subscribers` table with a unique `email` column and text columns for `country`, `city` and `timezone`. Location lookup uses ipapi.co. The meal planner sends submitted preferences and health considerations to the configured OpenAI assistant and requires `OPENAI_API_KEY` and `OPENAI_ASSISTANT_ID`. Use fictional inputs when demonstrating it. Set `SECRET_KEY` for Flask sessions. Local settings can be placed in an ignored `.env` file.
