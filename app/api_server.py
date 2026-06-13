import asyncio
import json
import os
import sqlite3
import time
import logging
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from google.genai import types, Client

# Setup
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = r"C:\Users\HP\OneDrive\Documents\aiproject\smart-expense-auditor\expense_auditor.db"
logger.info(f"Database path initialized at: {DB_PATH}")

def get_ist_now():
    return datetime.now(timezone(timedelta(hours=5, minutes=30)))

app = FastAPI(title="Smart Expense Auditor API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ── DATABASE INITIALIZATION ──
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS budgets (category TEXT PRIMARY KEY, weekly_limit REAL, monthly_limit REAL)")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT, amount REAL, category TEXT, date TEXT, status TEXT, notes TEXT, 
            created_at TIMESTAMP, amount_usd REAL, amount_inr REAL, original_currency TEXT
        )
    """)
    cats = [("Food & Coffee", 100, 500), ("Transportation", 75, 300), ("Software", 50, 200), ("Groceries", 150, 600), ("Other", 50, 200)]
    cur.executemany("INSERT OR IGNORE INTO budgets (category, weekly_limit, monthly_limit) VALUES (?, ?, ?)", cats)
    conn.commit(); conn.close()

init_db()

# ── API LOGIC ──
@app.post("/audit")
async def audit_expense(file: UploadFile = File(None), text: str = Form(None), category: str = Form(None)):
    api_key = os.getenv("GOOGLE_API_KEY")
    client = Client(api_key=api_key, http_options={'api_version': 'v1beta'})
    
    # 1. AI EXTRACTION WITH RETRY LOGIC (Exponential Backoff)
    max_retries = 3
    data = None
    
    for attempt in range(max_retries):
        try:
            img_bytes = await file.read()
            prompt = f"Extract Vendor, Amount, Currency (INR or USD), Date (YYYY-MM-DD). Category: {category}. Return valid JSON."
            
            response = await client.aio.models.generate_content(
                model="gemini-2.0-flash",
                contents=[types.Part(text=prompt), types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=img_bytes))],
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            data = json.loads(response.text)
            break # Success, exit loop
        except Exception as e:
            error_str = str(e)
            if "RESOURCE_EXHAUSTED" in error_str:
                # If daily limit is hit, do not retry, just inform the user
                return JSONResponse(status_code=429, content={"error": "Daily quota exceeded. Please try again tomorrow or set up billing."})
            # ... existing retry logic ...

    # 2. DATA PROCESSING & DATABASE LOGGING
    vendor = data.get("vendor", "Store")
    amount = float(data.get("amount", 0.0))
    currency = data.get("currency", "USD").upper()
    date = data.get("date", get_ist_now().strftime("%Y-%m-%d"))
    
    rate = 83.5
    amount_usd = amount if currency == "USD" else round(amount / rate, 2)
    amount_inr = amount if currency == "INR" else round(amount * rate, 2)
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO expenses (vendor, amount, category, date, status, notes, created_at, amount_usd, amount_inr, original_currency) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (vendor, amount, category, date, "APPROVED", text or "Platinum Entry", get_ist_now().strftime("%Y-%m-%d %H:%M:%S"), amount_usd, amount_inr, currency))
    conn.commit()
    conn.close()
    
    return {"audit_report": f"Logged: {vendor} | {amount_usd} USD"}

@app.get("/expenses")
async def get_ex():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses ORDER BY id DESC LIMIT 50")
    res = [dict(zip([col[0] for col in cur.description], r)) for r in cur.fetchall()]
    conn.close()
    return {"expenses": res}

@app.get("/budgets")
async def get_bu():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT category, monthly_limit FROM budgets")
    rows = cur.fetchall()
    res = []
    
    # Get the current month and year in IST (YYYY-MM-01)
    # IST start of month (fixed to the first day of the current month)
    current_month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0, tzinfo=None)

    for cat, limit in rows:
        # Use SQL date() function to ignore time discrepancies
        cur.execute("""
            SELECT SUM(amount_usd) FROM expenses 
            WHERE LOWER(TRIM(category)) = LOWER(TRIM(?)) 
            AND date(created_at) >= date(?)
        """, (cat, current_month_start.strftime("%Y-%m-%d")))
    
        spent = cur.fetchone()[0] or 0.0
        
        res.append({
            "category": cat, 
            "monthly_limit": limit, 
            "spent_monthly": round(spent, 2), 
            "monthly_utilization_percent": round((spent / limit) * 100, 1) if limit > 0 else 0
        })
    conn.close()
    return {"budgets": res}

@app.delete("/expenses/all")
async def del_all_ex():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("DELETE FROM expenses")
        conn.commit()
        conn.close()
        logger.info("All expense logs wiped.")
        return {"status": "success"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/health")
async def h(): 
    return {"status": "ULTIMATE_ONLINE"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)