import sqlite3
import os
from datetime import datetime, timedelta
import re

DB_PATH = "expense_auditor.db"
CONVERSION_RATE = 83.5 # 1 USD = 83.5 INR

def normalize_date(date_str):
    """Normalize messy date strings to YYYY-MM-DD."""
    if not date_str:
        return datetime.now().strftime("%Y-%m-%d")
    
    # Try YYYY-MM-DD
    match = re.match(r"(\d{4})[- /](\d{1,2})[- /](\d{1,2})", date_str)
    if match:
        return f"{match.group(1)}-{int(match.group(2)):02d}-{int(match.group(3)):02d}"
    
    # Try MM/DD/YYYY
    match = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", date_str)
    if match:
        return f"{match.group(3)}-{int(match.group(1)):02d}-{int(match.group(2)):02d}"

    # Try DD-MM-YYYY
    match = re.match(r"(\d{1,2})-(\d{1,2})-(\d{4})", date_str)
    if match:
        return f"{match.group(3)}-{int(match.group(2)):02d}-{int(match.group(1)):02d}"

    return date_str # Fallback

def fix_timestamp(ts_str):
    """Convert UTC timestamp string to IST (+5:30)."""
    try:
        dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        ist_dt = dt + timedelta(hours=5, minutes=30)
        return ist_dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return ts_str

def main():
    if not os.path.exists(DB_PATH):
        print(f"Error: {DB_PATH} not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("--- Database Migration & Cleanup ---")

    # 1. Add new columns if they don't exist
    try:
        cursor.execute("ALTER TABLE expenses ADD COLUMN amount_usd REAL")
        cursor.execute("ALTER TABLE expenses ADD COLUMN amount_inr REAL")
        cursor.execute("ALTER TABLE expenses ADD COLUMN original_currency TEXT")
        print("[OK] Added new columns: amount_usd, amount_inr, original_currency")
    except sqlite3.OperationalError:
        print("[INFO] Columns already exist or migration partially done.")

    # 2. Fetch all records
    cursor.execute("SELECT * FROM expenses")
    rows = cursor.fetchall()

    print(f"Processing {len(rows)} records...")

    for row in rows:
        eid = row['id']
        old_date = row['date']
        old_amount = row['amount']
        old_ts = row['created_at']

        # Normalize Date
        new_date = normalize_date(old_date)

        # Fix Timestamp to IST
        new_ts = fix_timestamp(old_ts)

        # Heuristic for Currency
        # Assume >= 1000 is INR, else USD
        if old_amount >= 1000:
            currency = "INR"
            amount_inr = old_amount
            amount_usd = round(old_amount / CONVERSION_RATE, 2)
        else:
            currency = "USD"
            amount_usd = old_amount
            amount_inr = round(old_amount * CONVERSION_RATE, 2)

        cursor.execute("""
            UPDATE expenses 
            SET date = ?, created_at = ?, amount_usd = ?, amount_inr = ?, original_currency = ?
            WHERE id = ?
        """, (new_date, new_ts, amount_usd, amount_inr, currency, eid))

    conn.commit()
    conn.close()
    print("[DONE] Migration and data normalization complete.")

if __name__ == "__main__":
    main()
