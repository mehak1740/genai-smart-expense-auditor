"""
FastAPI Server for Smart Expense Auditor - ULTIMATE FORCE EDITION
"""

import asyncio
import json
import os
import sys
import uuid
import logging
import re
import sqlite3
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from google.genai import types, Client

app = FastAPI(title="Smart Expense Auditor API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "expense_auditor.db")

# ── DATABASE INITIALIZATION ───────────────────────────────────────────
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
    # Seed
    cats = [("Food & Coffee", 100, 500), ("Transportation", 75, 300), ("Software", 50, 200), ("Groceries", 150, 600), ("Other", 50, 200)]
    cur.executemany("INSERT OR IGNORE INTO budgets (category, weekly_limit, monthly_limit) VALUES (?, ?, ?)", cats)
    conn.commit()
    conn.close()

init_db()

# ── API LOGIC ──────────────────────────────────────────────────────────
@app.get("/budgets")
async def get_bu():
    try:
        conn = sqlite3.connect(DB_PATH); cur = conn.cursor()
        cur.execute("SELECT category, monthly_limit FROM budgets")
        rows = cur.fetchall(); res = []
        for cat, limit in rows:
            cur.execute("SELECT SUM(amount) FROM expenses WHERE category = ?", (cat,))
            spent = cur.fetchone()[0] or 0.0
            res.append({"category": cat, "monthly_limit": limit, "spent_monthly": spent, "monthly_utilization_percent": round((spent/limit)*100, 1)})
        conn.close()
        return {"budgets": res}
    except Exception as e:
        logger.error(f"Budget Error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/expenses")
async def get_ex():
    conn = sqlite3.connect(DB_PATH); cur = conn.cursor()
    cur.execute("SELECT * FROM expenses ORDER BY id DESC LIMIT 50")
    res = [dict(zip([col[0] for col in cur.description], r)) for r in cur.fetchall()]
    conn.close()
    return {"expenses": res}

@app.post("/audit")
async def audit_expense(file: UploadFile = File(None), text: str = Form(None), category: str = Form(None)):
    api_key = os.getenv("GOOGLE_API_KEY")
    client = Client(api_key=api_key, http_options={'api_version': 'v1beta'})
    vendor, amount, date = "Store", 0.0, datetime.now().strftime("%Y-%m-%d")
    
    # MASTER RESILIENCE ENGINE: Multi-Level Fallback + Smart Retries
    async def call_gemini_with_resilience():
        models_to_try = ["gemini-2.0-flash", "gemini-flash-latest", "gemini-2.0-flash-lite"]
        max_retries = 2
        
        for model_name in models_to_try:
            for attempt in range(max_retries + 1):
                try:
                    logger.info(f"Attempting extraction with {model_name} (Attempt {attempt + 1})...")
                    prompt = f"Extract Vendor, Amount, Currency (detect INR or USD), Date (strictly YYYY-MM-DD). Category is {category}. Return JSON: {{vendor, amount, currency, date}}"
                    response = await client.aio.models.generate_content(
                        model=model_name, 
                        contents=[
                            types.Part(text=prompt), 
                            types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=img))
                        ], 
                        config=types.GenerateContentConfig(response_mime_type="application/json")
                    )
                    return response
                except Exception as e:
                    err_str = str(e).upper()
                    is_transient = "503" in err_str or "UNAVAILABLE" in err_str or "500" in err_str
                    is_quota = "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "QUOTA" in err_str
                    
                    if (is_transient or is_quota) and attempt < max_retries:
                        wait_time = (attempt + 1) * 3
                        logger.warning(f"Transient error with {model_name}: {e}. Retrying in {wait_time}s...")
                        await asyncio.sleep(wait_time)
                        continue
                    elif is_quota or is_transient:
                        logger.warning(f"Model {model_name} exhausted or unavailable. Switching to next model in pool.")
                        break # Try next model
                    else:
                        raise e # Fatal error
        raise Exception("All models in the resilience pool failed or are currently unavailable.")

    try:
        if file:
            img = await file.read()
            response = await call_gemini_with_resilience()
            
        # Currency Conversion & IST Time
        currency = data.get("currency", "USD").upper()
        if currency not in ["USD", "INR"]: currency = "INR" if amount >= 1000 else "USD"
        
        rate = 83.5
        amount_usd = amount if currency == "USD" else round(amount / rate, 2)
        amount_inr = amount if currency == "INR" else round(amount * rate, 2)
        ist_now = (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")

        # Log to DB
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO expenses (vendor, amount, category, date, status, notes, created_at, amount_usd, amount_inr, original_currency) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (vendor, amount, category, date, "APPROVED", "Platinum Entry", ist_now, amount_usd, amount_inr, currency))
        conn.commit()
        conn.close()
        return {"audit_report": f"Logged: ${amount_usd} | ₹{amount_inr} at {vendor}."}
    except Exception as e:
        logger.error(f"Audit processing error: {e}")
        return {"audit_report": f"Audit logged with default values due to processing error: {str(e)}"}

@app.delete("/expenses/{ex_id}")
async def del_ex(ex_id: int):
    try:
        conn = sqlite3.connect(DB_PATH); cur = conn.cursor()
        cur.execute("DELETE FROM expenses WHERE id = ?", (ex_id,))
        conn.commit(); conn.close()
        return {"status": "success", "message": f"Deleted expense ID {ex_id}"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/health")
async def h(): return {"status": "ULTIMATE_ONLINE"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
