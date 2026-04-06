"""
Database tools for the Smart Expense Auditor.
These functions are auto-converted to ADK FunctionTools.
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "expense_auditor.db")


def _get_connection() -> sqlite3.Connection:
    """Get a SQLite database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_budget(category: str) -> dict:
    """
    Queries the database for the current budget status of a given expense category.
    Returns the weekly and monthly limits, how much has been spent so far this week
    and this month, and the remaining budget for each period.

    Args:
        category: The expense category to check (e.g. 'Food & Coffee', 'Transportation',
                  'Software & Subscriptions', 'Entertainment', 'Groceries', 'Shopping',
                  'Utilities', 'Healthcare', 'Other').

    Returns:
        A dictionary containing budget limits, current spending, and remaining amounts.
    """
    conn = _get_connection()
    try:
        cursor = conn.cursor()

        # Get budget limits
        cursor.execute("SELECT weekly_limit, monthly_limit FROM budgets WHERE category = ?", (category,))
        budget = cursor.fetchone()

        if not budget:
            return {
                "error": f"No budget found for category: {category}",
                "available_categories": _get_all_categories(cursor)
            }

        weekly_limit = budget["weekly_limit"]
        monthly_limit = budget["monthly_limit"]

        # Calculate current week boundaries (Monday to Sunday)
        today = datetime.now()
        start_of_week = today - timedelta(days=today.weekday())
        start_of_week_str = start_of_week.strftime("%Y-%m-%d")

        # Calculate current month boundaries
        start_of_month = today.replace(day=1)
        start_of_month_str = start_of_month.strftime("%Y-%m-%d")
        today_str = today.strftime("%Y-%m-%d")

        # Get weekly spending
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE category = ? AND date >= ? AND date <= ?",
            (category, start_of_week_str, today_str)
        )
        spent_this_week = cursor.fetchone()["total"]

        # Get monthly spending
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE category = ? AND date >= ? AND date <= ?",
            (category, start_of_month_str, today_str)
        )
        spent_this_month = cursor.fetchone()["total"]

        remaining_weekly = weekly_limit - spent_this_week
        remaining_monthly = monthly_limit - spent_this_month

        return {
            "category": category,
            "weekly_limit": weekly_limit,
            "monthly_limit": monthly_limit,
            "spent_this_week": round(spent_this_week, 2),
            "spent_this_month": round(spent_this_month, 2),
            "remaining_weekly": round(remaining_weekly, 2),
            "remaining_monthly": round(remaining_monthly, 2),
            "weekly_utilization_percent": round((spent_this_week / weekly_limit) * 100, 1) if weekly_limit > 0 else 0,
            "monthly_utilization_percent": round((spent_this_month / monthly_limit) * 100, 1) if monthly_limit > 0 else 0,
        }
    finally:
        conn.close()


def log_expense(vendor: str, amount: float, category: str, date: str, status: str, notes: str) -> dict:
    """
    Logs a new expense entry into the database after auditing.

    Args:
        vendor: The name of the store or service (e.g. 'Starbucks', 'Uber').
        amount: The expense amount as a number (e.g. 5.50).
        category: The expense category (e.g. 'Food & Coffee', 'Transportation').
        date: The date of the expense in YYYY-MM-DD format (e.g. '2026-04-03').
        status: The audit decision - one of 'APPROVED', 'WARNING', or 'OVER_BUDGET'.
        notes: Additional notes about the audit decision or expense.

    Returns:
        A confirmation dictionary with the new expense ID.
    """
    conn = _get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO expenses (date, vendor, category, amount, status, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (date, vendor, category, amount, status, notes)
        )
        conn.commit()

        expense_id = cursor.lastrowid

        return {
            "success": True,
            "expense_id": expense_id,
            "message": f"Expense logged successfully (ID: {expense_id}): ${amount:.2f} at {vendor} [{status}]"
        }
    finally:
        conn.close()


def get_spending_summary() -> dict:
    """
    Returns a comprehensive spending dashboard summary including totals by category,
    budget utilization percentages, and recent expense history.
    This is used by the frontend dashboard to render charts and tables.

    Returns:
        A dictionary containing category summaries, recent expenses, and overall totals.
    """
    conn = _get_connection()
    try:
        cursor = conn.cursor()

        today = datetime.now()
        start_of_week = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
        start_of_month = today.replace(day=1).strftime("%Y-%m-%d")
        today_str = today.strftime("%Y-%m-%d")

        # Get all budgets with spending
        cursor.execute("SELECT * FROM budgets ORDER BY category")
        budgets = [dict(row) for row in cursor.fetchall()]

        category_summaries = []
        for budget in budgets:
            cat = budget["category"]

            # Weekly spending
            cursor.execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE category = ? AND date >= ? AND date <= ?",
                (cat, start_of_week, today_str)
            )
            weekly_spent = cursor.fetchone()["total"]

            # Monthly spending
            cursor.execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE category = ? AND date >= ? AND date <= ?",
                (cat, start_of_month, today_str)
            )
            monthly_spent = cursor.fetchone()["total"]

            category_summaries.append({
                "category": cat,
                "weekly_limit": budget["weekly_limit"],
                "monthly_limit": budget["monthly_limit"],
                "spent_this_week": round(weekly_spent, 2),
                "spent_this_month": round(monthly_spent, 2),
                "remaining_weekly": round(budget["weekly_limit"] - weekly_spent, 2),
                "remaining_monthly": round(budget["monthly_limit"] - monthly_spent, 2),
                "weekly_utilization": round((weekly_spent / budget["weekly_limit"]) * 100, 1) if budget["weekly_limit"] > 0 else 0,
                "monthly_utilization": round((monthly_spent / budget["monthly_limit"]) * 100, 1) if budget["monthly_limit"] > 0 else 0,
            })

        # Recent expenses
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC, created_at DESC LIMIT 20")
        recent_expenses = [dict(row) for row in cursor.fetchall()]

        # Overall totals
        cursor.execute("SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE date >= ?", (start_of_week,))
        total_weekly = cursor.fetchone()["total"]

        cursor.execute("SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE date >= ?", (start_of_month,))
        total_monthly = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as count FROM expenses")
        total_count = cursor.fetchone()["count"]

        # Status breakdown
        cursor.execute("""
            SELECT status, COUNT(*) as count, COALESCE(SUM(amount), 0) as total
            FROM expenses GROUP BY status
        """)
        status_breakdown = [dict(row) for row in cursor.fetchall()]

        return {
            "category_summaries": category_summaries,
            "recent_expenses": recent_expenses,
            "total_weekly_spending": round(total_weekly, 2),
            "total_monthly_spending": round(total_monthly, 2),
            "total_expense_count": total_count,
            "status_breakdown": status_breakdown,
        }
    finally:
        conn.close()


def _get_all_categories(cursor) -> list:
    """Helper to get all available categories."""
    cursor.execute("SELECT category FROM budgets ORDER BY category")
    return [row["category"] for row in cursor.fetchall()]
