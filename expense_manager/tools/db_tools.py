import sqlite3
import os
from datetime import datetime, timedelta, timezone

# Change this:
# DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "expense_auditor.db")

# To this:
DB_PATH = r"C:\Users\HP\OneDrive\Documents\aiproject\smart-expense-auditor\expense_auditor.db"

def _get_connection():
    # Use check_same_thread=False to prevent connection issues in Streamlit
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def log_expense(vendor: str, amount: float, category: str, date: str, status: str, notes: str) -> dict:
    """Logs a new expense entry into the database with validated connection."""
    conn = _get_connection()
    try:
        cursor = conn.cursor()
        
        # Consistent Currency Logic
        rate = 83.5
        amount_usd = round(amount / rate, 2) if amount >= 1000 else amount
        amount_inr = round(amount * rate, 2) if amount < 1000 else amount
        currency = "INR" if amount >= 1000 else "USD"
        
        ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
        
        cursor.execute("""
            INSERT INTO expenses 
            (vendor, amount, category, date, status, notes, created_at, amount_usd, amount_inr, original_currency) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (vendor, float(amount), category, date, status, notes, ist_now.strftime("%Y-%m-%d %H:%M:%S"), amount_usd, amount_inr, currency))
        
        conn.commit()
        print(f"DEBUG: Successfully committed expense for {vendor} to DB.") # This will show in terminal
        return {"success": True, "expense_id": cursor.lastrowid}
    except Exception as e:
        print(f"DEBUG: Database error: {e}")
        raise e
    finally:
        conn.close()

def get_spending_summary() -> dict:
    """Returns data keyed for direct compatibility with frontend graphs."""
    conn = _get_connection()
    try:
        cursor = conn.cursor()
        
        # IST Awareness
        ist_tz = timezone(timedelta(hours=5, minutes=30))
        today = datetime.now(ist_tz)
        
        # This will correctly identify the start of the month in IST
        start_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("SELECT * FROM budgets")
        budgets = [dict(row) for row in cursor.fetchall()]

        processed_budgets = []
        for b in budgets:
            cat = b["category"]
            cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE category = ? AND date >= ?", (cat, start_of_month))
            spent = cursor.fetchone()[0]
            
            processed_budgets.append({
                "category": cat,
                "monthly_limit": b["monthly_limit"],
                "spent_monthly": round(spent, 2), # Key name fixed for frontend
                "monthly_utilization_percent": round((spent / b["monthly_limit"] * 100), 1) if b["monthly_limit"] > 0 else 0
            })

        return {"budgets": processed_budgets}
    finally:
        conn.close()