from flask import Flask 
from dotenv import load_dotenv
import os 

load_dotenv()

# Create flask app
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

#Register blueprints
from routes import main_routes, meal_routes, blog_routes, bmi_routes, fatpercentage_routes
app.register_blueprint(main_routes.bp)
app.register_blueprint(meal_routes.bp)
app.register_blueprint(blog_routes.bp)
app.register_blueprint(bmi_routes.bp)
app.register_blueprint(fatpercentage_routes.bp)

if __name__ == "__main__":
    app.run(debug=True)