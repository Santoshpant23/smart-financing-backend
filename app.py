"""
🎯 EXPENSE TRACKER - Main Flask Application
This is the heart of our expense tracking app that will:
1. Handle CSV file uploads from React
2. Process expense data and store in database  
3. Provide insights about spending patterns
"""

import os
from flask import Flask
from flask_cors import CORS
from routes.expense_routes import expense_bp  # Our main expense handling routes
from Models import db, Category


def setup_default_categories():
    """
    🏷️ Create basic expense categories for auto-sorting transactions
    These help automatically categorize expenses based on keywords
    """
    if Category.query.count() == 0:  # Only create if database is empty
        categories = [
            {'name': 'Travel', 'keywords': 'uber,lyft,taxi,flight,hotel', 'color_code': '#FF6B6B'},
            {'name': 'SaaS', 'keywords': 'subscription,software,monthly', 'color_code': '#4ECDC4'}, 
            {'name': 'Food', 'keywords': 'restaurant,coffee,lunch,dinner', 'color_code': '#45B7D1'},
            {'name': 'Office', 'keywords': 'office,supplies,equipment', 'color_code': '#96CEB4'},
            {'name': 'Other', 'keywords': '', 'color_code': '#95A5A6'}  # Catch-all category
        ]
        
        for cat_data in categories:
            db.session.add(Category(**cat_data))
        
        db.session.commit()
        print("✅ Default expense categories created!")


def create_app():
    """
    🏗️ Build and configure our Flask application
    """
    app = Flask(__name__)
    
    # 🌐 Allow React frontend to communicate with our backend  
    CORS(app, origins=["http://localhost:3000", "http://localhost:5173"])
    
    # 🔧 Load environment variables from .env file
    from dotenv import load_dotenv
    load_dotenv()
    
    # ⚙️ App Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    app.config['DEBUG'] = True  # Show detailed errors during development
    app.config['UPLOAD_FOLDER'] = 'uploads'  # Where to store uploaded CSV files
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB file size limit

    # 🗄️ Database Setup - Using your PostgreSQL from .env
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        # Fallback to SQLite for development if no PostgreSQL
        database_url = 'sqlite:///expenses.db'
        print("⚠️ Using SQLite database (PostgreSQL not configured)")
    else:
        print("✅ Using PostgreSQL database")
        
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Saves memory
    
    # 🔗 Connect database to our app
    db.init_app(app)
    
    # 🗂️ Create database tables and add default categories
    with app.app_context():
        db.create_all()
        setup_default_categories()
    
    # 📋 Register our expense handling routes 
    app.register_blueprint(expense_bp, url_prefix="/api")
    
    # 🏠 Simple home page to verify backend is running
    @app.route("/")
    def home():
        return {"message": "💰 Expense Tracker Backend is Running!", "status": "healthy"}
    
    return app


# 🚀 Start the application
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)