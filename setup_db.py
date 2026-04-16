"""
Database Setup Script for Smart Expense Auditor
Run this once to create and seed the SQLite database.

Usage:
    python setup_db.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expense_auditor.db")


def create_tables(conn: sqlite3.Connection):
    """Create the budgets and expenses tables."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            category TEXT PRIMARY KEY,
            weekly_limit REAL NOT NULL,
            monthly_limit REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            vendor TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'APPROVED',
            notes TEXT DEFAULT '',
            created_at TIMESTAMP,
            amount_usd REAL,
            amount_inr REAL,
            original_currency TEXT,
            FOREIGN KEY (category) REFERENCES budgets(category)
        )
    """)

    conn.commit()
    print("[OK] Tables created successfully.")


def seed_budgets(conn: sqlite3.Connection):
    """Seed default budget categories."""
    cursor = conn.cursor()

    budgets = [
        ("Food & Coffee", 50.00, 200.00),
        ("Transportation", 75.00, 300.00),
        ("Software & Subscriptions", 30.00, 100.00),
        ("Entertainment", 40.00, 150.00),
        ("Groceries", 100.00, 400.00),
        ("Shopping", 60.00, 250.00),
        ("Utilities", 50.00, 200.00),
        ("Healthcare", 50.00, 200.00),
        ("Other", 30.00, 100.00),
    ]

    cursor.executemany(
        "INSERT OR REPLACE INTO budgets (category, weekly_limit, monthly_limit) VALUES (?, ?, ?)",
        budgets
    )

    conn.commit()
    print(f"[OK] Seeded {len(budgets)} budget categories.")


def seed_sample_expenses(conn: sqlite3.Connection):
    """Seed a few sample expenses to make the dashboard look interesting."""
    cursor = conn.cursor()

    sample_expenses = [
        ("2026-04-01", "Starbucks", "Food & Coffee", 5.50, "APPROVED", "Morning latte"),
        ("2026-04-01", "Uber", "Transportation", 12.00, "APPROVED", "Ride to office"),
        ("2026-04-02", "Whole Foods", "Groceries", 45.30, "APPROVED", "Weekly groceries"),
        ("2026-04-02", "Netflix", "Entertainment", 15.99, "APPROVED", "Monthly subscription"),
        ("2026-04-03", "Starbucks", "Food & Coffee", 6.25, "APPROVED", "Coffee and pastry"),
        ("2026-04-03", "Amazon", "Shopping", 29.99, "WARNING", "Phone case"),
        ("2026-04-04", "Spotify", "Software & Subscriptions", 9.99, "APPROVED", "Music subscription"),
        ("2026-04-04", "Shell Gas", "Transportation", 55.00, "WARNING", "Gas fill-up"),
        ("2026-04-05", "Chipotle", "Food & Coffee", 14.50, "APPROVED", "Lunch burrito bowl"),
        ("2026-04-05", "CVS Pharmacy", "Healthcare", 22.50, "APPROVED", "Vitamin supplements"),
        ("2026-04-06", "Starbucks", "Food & Coffee", 5.75, "WARNING", "Approaching weekly coffee limit"),
        ("2026-04-06", "Lyft", "Transportation", 18.50, "APPROVED", "Ride to airport"),
    ]

    # Prepare seed data with dual currency and IST timestamps
    rate = 83.5
    processed_seeds = []
    from datetime import datetime, timedelta, timezone
    ist_now = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")

    for e in sample_expenses:
        date, vendor, cat, amt, status, note = e
        currency = "INR" if amt >= 1000 else "USD"
        amt_usd = amt if currency == "USD" else round(amt / rate, 2)
        amt_inr = amt if currency == "INR" else round(amt * rate, 2)
        processed_seeds.append((date, vendor, cat, amt, status, note, ist_now, amt_usd, amt_inr, currency))

    cursor.executemany(
        "INSERT INTO expenses (date, vendor, category, amount, status, notes, created_at, amount_usd, amount_inr, original_currency) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        processed_seeds
    )

    conn.commit()
    print(f"[OK] Seeded {len(sample_expenses)} sample expenses.")


def main():
    """Main setup function."""
    print(f"[DB] Setting up database at: {DB_PATH}")
    print("-" * 50)

    # Remove existing database to start fresh
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("[CLEAN] Removed existing database.")

    conn = sqlite3.connect(DB_PATH)

    try:
        create_tables(conn)
        seed_budgets(conn)
        seed_sample_expenses(conn)

        # Verify
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM budgets")
        budget_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM expenses")
        expense_count = cursor.fetchone()[0]

        print("-" * 50)
        print(f"[DONE] Database ready! {budget_count} budgets, {expense_count} expenses.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
