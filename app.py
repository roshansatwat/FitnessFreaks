from flask import Flask 
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from extensions import limiter

import os 

load_dotenv()


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Public base URL used in canonical links and social sharing tags.
# Set SITE_URL in the environment when the deployment URL changes.
app.config["SITE_URL"] = os.getenv(
    "SITE_URL", "https://fitnessfreaks-production.up.railway.app"
).rstrip("/")


@app.context_processor
def inject_site_url():
    return {"site_url": app.config["SITE_URL"]}

limiter.init_app(app)

from routes.main_routes import bp as main_routes
from routes.meal_routes import bp as meal_routes
from routes.blog_routes import bp as blog_routes
from routes.bmi_routes import bp as bmi_routes
from routes.fatpercentage_routes import bp as fatpercentage_routes
from routes.aboutus_routes import bp as aboutus_routes
from routes.contactus_routes import bp as contactus_routes
from routes.privacypolicy_routes import bp as privacypolicy_routes
from routes.login_routes import bp as login_routes
from routes.macro_calculator_routes import bp as macro_calculator_routes
from routes.programs_routes import bp as programs_routes
from routes.blog1_routes import bp as blog1_routes
from routes.blog2_routes import bp as blog2_routes
from routes.blog3_routes import bp as blog3_routes

app.register_blueprint(main_routes)
app.register_blueprint(meal_routes)
app.register_blueprint(blog_routes)
app.register_blueprint(bmi_routes)
app.register_blueprint(fatpercentage_routes)
app.register_blueprint(aboutus_routes)
app.register_blueprint(contactus_routes)
app.register_blueprint(privacypolicy_routes)
app.register_blueprint(login_routes)
app.register_blueprint(macro_calculator_routes)
app.register_blueprint(programs_routes)
app.register_blueprint(blog1_routes)
app.register_blueprint(blog2_routes)
app.register_blueprint(blog3_routes)

if __name__ == "__main__":
    app.run()
