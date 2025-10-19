"""
🚀 EXPENSE ROUTES - Main API endpoints for React frontend

These are the "endpoints" that your React app will call:
- Upload CSV files with expense data
- Get list of all expenses  
- Get spending insights by category
"""

import os
import pandas as pd
from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from werkzeug.utils import secure_filename
from datetime import datetime
from Models import db, Transaction, Category

# 📋 Blueprint = a way to organize related routes together
expense_bp = Blueprint('expenses', __name__)

# 📄 What file types we accept for upload
ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    """✅ Check if uploaded file is a CSV"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def categorize_expense(description):
    """
    🎯 Smart expense categorization based on description
    Looks for keywords to automatically sort expenses
    """
    description_lower = description.lower()
    categories = Category.query.all()
    
    for category in categories:
        keywords = category.get_keywords()
        for keyword in keywords:
            if keyword and keyword in description_lower:
                return category.name
    
    return "Other"  # Default category if no match found


def extract_company_name(description):
    """
    🏢 Try to extract company name from transaction description
    Simple approach: take first few words before common patterns
    """
    # Remove common patterns and get clean company name
    description = description.replace('*', '').strip()
    
    # Split by common separators and take first meaningful part
    parts = description.split(' - ')[0].split(' / ')[0].split(',')[0]
    
    # Take first 2-3 words as company name
    words = parts.split()
    if len(words) >= 2:
        return ' '.join(words[:2])
    return words[0] if words else description[:20]


@expense_bp.route('/upload-csv', methods=['POST'])
@cross_origin()
def upload_csv():
    """
    📤 Upload and process CSV file with expense data
    This is the main endpoint your React app will use
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'message': 'Please upload a CSV file'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        upload_folder = 'uploads'
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        # 📊 Process CSV with pandas
        df = pd.read_csv(file_path)
        
        # Validate required columns (adjust these based on your CSV format)
        required_columns = ['date', 'description', 'amount']  # Adjust as needed
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return jsonify({
                'success': False, 
                'message': f'CSV missing required columns: {missing_columns}',
                'available_columns': list(df.columns)
            }), 400
        
        # 🔄 Process each expense row
        processed_count = 0
        for index, row in df.iterrows():
            try:
                # Parse date (adjust format as needed)
                if pd.isna(row['date']):
                    continue
                    
                expense_date = pd.to_datetime(row['date']).date()
                description = str(row['description'])
                amount = float(row['amount'])
                
                # 🤖 Auto-categorize expense
                company = extract_company_name(description)
                category = categorize_expense(description)
                
                # 💾 Save to database
                transaction = Transaction(
                    source_file=filename,
                    transaction_date=expense_date,
                    description=description,
                    amount=amount,
                    company_name=company,
                    category=category
                )
                
                db.session.add(transaction)
                processed_count += 1
                
            except Exception as row_error:
                print(f"Error processing row {index}: {row_error}")
                continue
        
        # Save all transactions to database
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {processed_count} expenses',
            'processed_count': processed_count,
            'total_rows': len(df)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Error processing CSV: {str(e)}'
        }), 500


@expense_bp.route('/expenses', methods=['GET'])
@cross_origin()
def get_expenses():
    """
    📋 Get list of all expenses with optional filtering
    Your React app will call this to display expense data
    """
    try:
        # Get query parameters for filtering
        category = request.args.get('category')
        limit = request.args.get('limit', 100, type=int)
        
        # Build database query
        query = Transaction.query.order_by(Transaction.transaction_date.desc())
        
        # Apply filters if provided
        if category and category != 'all':
            query = query.filter(Transaction.category == category)
        
        # Get expenses with limit
        expenses = query.limit(limit).all()
        
        return jsonify({
            'success': True,
            'expenses': [expense.to_json() for expense in expenses],
            'count': len(expenses)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching expenses: {str(e)}'
        }), 500


@expense_bp.route('/categories', methods=['GET'])
@cross_origin()
def get_categories():
    """
    🏷️ Get all expense categories
    Useful for React dropdowns and filtering
    """
    try:
        categories = Category.query.all()
        return jsonify({
            'success': True,
            'categories': [{
                'id': cat.id,
                'name': cat.name,
                'color_code': cat.color_code
            } for cat in categories]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching categories: {str(e)}'
        }), 500


@expense_bp.route('/insights', methods=['GET'])
@cross_origin()
def get_insights():
    """
    📊 Get spending insights and statistics
    This provides data for charts and summaries in React
    """
    try:
        # Basic statistics
        total_expenses = Transaction.query.count()
        total_amount = db.session.query(db.func.sum(Transaction.amount)).scalar() or 0
        
        # Spending by category
        from sqlalchemy import func
        category_spending = db.session.query(
            Transaction.category,
            func.count(Transaction.id).label('count'),
            func.sum(Transaction.amount).label('total')
        ).group_by(Transaction.category).all()
        
        # Recent expenses (last 5)
        recent_expenses = Transaction.query.order_by(
            Transaction.transaction_date.desc()
        ).limit(5).all()
        
        # Top spending categories
        top_categories = sorted(
            category_spending, 
            key=lambda x: float(x.total or 0), 
            reverse=True
        )[:5]
        
        return jsonify({
            'success': True,
            'insights': {
                'total_expenses': total_expenses,
                'total_amount': float(total_amount),
                'category_breakdown': [{
                    'category': cat.category or 'Uncategorized',
                    'count': cat.count,
                    'total': float(cat.total or 0)
                } for cat in category_spending],
                'top_categories': [{
                    'category': cat.category or 'Uncategorized', 
                    'total': float(cat.total or 0)
                } for cat in top_categories],
                'recent_expenses': [expense.to_json() for expense in recent_expenses]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error generating insights: {str(e)}'
        }), 500