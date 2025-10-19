# 💰 Expense Tracker Backend

A simple Flask backend for processing and analyzing business expense data from CSV files.

## 🎯 What This Does

1. **Upload CSV Files** - Upload expense data from your accounting software
2. **Auto-Categorize** - Automatically sort expenses into categories (Travel, SaaS, Food, etc.)
3. **Generate Insights** - Get spending summaries and analytics
4. **JSON API** - Provides data for React frontend

## 🏗️ Project Structure

```
backend/
├── app.py                    # 🚀 Main Flask application
├── Models/
│   ├── models.py            # 🗄️ Database structure (Transaction, Category)
│   └── __init__.py
├── routes/
│   └── expense_routes.py    # 📋 API endpoints for React
├── uploads/                 # 📁 Where CSV files are stored
├── sample_expenses.csv      # 📊 Test data file
├── .env                     # 🔐 Environment variables (database URL)
└── requirements.txt         # 📦 Python dependencies
```

## 🚀 How to Run

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**

   - Update `.env` with your database URL
   - Or it will use SQLite by default

3. **Start the server:**

   ```bash
   python app.py
   ```

4. **Backend runs on:** `http://localhost:5000`

## 📋 API Endpoints for React

| Method | Endpoint          | Description                         |
| ------ | ----------------- | ----------------------------------- |
| `POST` | `/api/upload-csv` | Upload and process CSV expense file |
| `GET`  | `/api/expenses`   | Get all expenses (with filtering)   |
| `GET`  | `/api/categories` | Get expense categories              |
| `GET`  | `/api/insights`   | Get spending analytics              |

## 📊 CSV Format Expected

Your CSV should have these columns:

- `date` - Transaction date (YYYY-MM-DD)
- `description` - What the expense was for
- `amount` - Dollar amount (positive number)

**Example:**

```csv
date,description,amount
2024-01-15,"UBER TRIP 123 NEW YORK",25.50
2024-01-16,"STARBUCKS COFFEE SHOP",8.75
2024-01-17,"AWS AMAZON WEB SERVICES",120.00
```

## 🤖 Auto-Categorization

The system automatically sorts expenses based on keywords:

- **Travel:** uber, lyft, taxi, flight, hotel
- **SaaS:** subscription, software, monthly
- **Food:** restaurant, coffee, lunch, dinner
- **Office:** office, supplies, equipment

## 🔧 Development Notes

- Uses PostgreSQL database (from .env file)
- Falls back to SQLite if PostgreSQL not configured
- CORS enabled for React frontend
- Debug mode enabled for development
- File uploads limited to 10MB

## 📱 Next Steps

This backend is ready for a React frontend that will:

1. Upload CSV files via drag-and-drop
2. Display expense data in tables/charts
3. Show spending insights and categories
4. Filter expenses by date/category

Ready to build the React frontend! 🚀
