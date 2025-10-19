"""
🗄️ DATABASE MODELS - The structure of our expense data

These are like tables in a spreadsheet, but in a database:
1. Transaction = Individual expense records (each row from CSV)
2. Category = Expense categories (Travel, Food, etc.)
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Transaction(db.Model):
    """
    💳 Individual Expense Record
    Each expense from your CSV becomes one Transaction record
    """
    __tablename__ = 'transactions'
    
    # 🆔 Unique ID for each transaction
    id = db.Column(db.Integer, primary_key=True)
    
    # 📁 Track which CSV file this came from (for user reference)
    source_file = db.Column(db.String(255), nullable=False)
    
    # 💰 Core expense information (the important stuff!)
    transaction_date = db.Column(db.Date, nullable=False)  # When expense happened
    description = db.Column(db.Text, nullable=False)       # What it was for
    amount = db.Column(db.Numeric(10, 2), nullable=False)  # How much money
    
    # 🏷️ Smart categorization (auto-generated)
    company_name = db.Column(db.String(255))  # "Uber", "Starbucks", etc.
    category = db.Column(db.String(100))      # "Travel", "Food", "SaaS"
    
    # ⏰ When we added this to our database
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Transaction: {self.company_name} - ${self.amount}>'
    
    def to_json(self):
        """🔄 Convert to dictionary for sending to React frontend"""
        return {
            'id': self.id,
            'source_file': self.source_file,
            'date': self.transaction_date.isoformat() if self.transaction_date else None,
            'description': self.description,
            'amount': float(self.amount) if self.amount else 0,
            'company': self.company_name,
            'category': self.category,
            'created_at': self.created_at.isoformat()
        }


class Category(db.Model):
    """
    🏷️ Expense Categories for Auto-Sorting
    Helps automatically sort expenses: "Uber" → "Travel"
    """
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)  # "Travel", "Food"
    keywords = db.Column(db.Text)  # "uber,taxi,flight" for matching
    color_code = db.Column(db.String(7))  # Color for charts: "#FF5733"
    
    def __repr__(self):
        return f'<Category: {self.name}>'
    
    def get_keywords(self):
        """📝 Return list of keywords for matching expense descriptions"""
        if self.keywords:
            return [keyword.strip().lower() for keyword in self.keywords.split(',')]
        return []