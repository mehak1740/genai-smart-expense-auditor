import sqlite3
DB_PATH = r"C:\Users\HP\OneDrive\Documents\aiproject\smart-expense-auditor\expense_auditor.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
# Check if tables exist
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables found:", cur.fetchall())
# Add a dummy record
cur.execute("INSERT INTO expenses (vendor, amount) VALUES ('Test Store', 10.0)")
conn.commit()
conn.close()
print("Test record inserted successfully.")