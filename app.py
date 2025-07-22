from flask import Flask 
from dotenv import load_dotenv
# from utils.database import init_db  # Removed for PostgreSQL migration
from flask_cors import CORS
import os 

load_dotenv()
# init_db()  # Removed for PostgreSQL migration

# Create flask app
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

#Register blueprints
from routes.main_routes import bp as main_routes
from routes.meal_routes import bp as meal_routes
from routes.blog_routes import bp as blog_routes
from routes.bmi_routes import bp as bmi_routes
from routes.fatpercentage_routes import bp as fatpercentage_routes

app.register_blueprint(main_routes)
app.register_blueprint(meal_routes)
app.register_blueprint(blog_routes)
app.register_blueprint(bmi_routes)
app.register_blueprint(fatpercentage_routes)

if __name__ == "__main__":
    app.run(debug=True)