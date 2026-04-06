"""
FastAPI Server for Smart Expense Auditor
Wraps the ADK multi-agent system in an HTTP API.

Usage:
    uvicorn app.api_server:app --reload --port 8001
"""

import asyncio
import base64
import json
import os
import sys
import uuid
import traceback
import logging

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from expense_manager import root_agent, reporting_agent
from expense_manager.tools.db_tools import get_spending_summary, query_budget

# ── App Setup ──────────────────────────────────────────────────────
app = FastAPI(
    title="Smart Expense Auditor API",
    description="Multi-agent expense auditing powered by Google ADK & Gemini",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── ADK Runner Setup ──────────────────────────────────────────────
APP_NAME = "expense_auditor"
session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)


# ── Helper Functions ──────────────────────────────────────────────
async def run_agent(user_message_content: types.Content) -> str:
    """Run the ADK agent pipeline with the given content and return the final response."""
    user_id = "default_user"
    session_id = str(uuid.uuid4())

    logger.info(f"Creating session: {session_id}")

    # Create a new session
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
    )

    logger.info(f"Session created. Running agent pipeline...")

    final_response = ""

    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message_content,
        ):
            # Log every event for debugging
            logger.info(f"Event received: author={getattr(event, 'author', 'N/A')}, "
                       f"is_final={event.is_final_response() if hasattr(event, 'is_final_response') else 'N/A'}")

            if hasattr(event, 'content') and event.content and hasattr(event.content, 'parts') and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        logger.info(f"  Text part: {part.text[:200]}...")

            # Collect final response
            if event.is_final_response():
                if hasattr(event, 'content') and event.content and hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            final_response += part.text

    except Exception as e:
        logger.error(f"Error during agent run: {type(e).__name__}: {str(e)}")
        logger.error(traceback.format_exc())
        raise

    if not final_response:
        # Fallback: try to get from session state
        logger.warning("No final response collected from events. Checking session state...")
        try:
            session = await session_service.get_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=session_id,
            )
            if session and hasattr(session, 'state'):
                audit_report = session.state.get("audit_report", "")
                extracted = session.state.get("extracted_expense", "")
                if audit_report:
                    final_response = str(audit_report)
                    logger.info(f"Got audit_report from session state")
                elif extracted:
                    final_response = f"Extracted expense data: {extracted}"
                    logger.info(f"Got extracted_expense from session state")
        except Exception as state_err:
            logger.error(f"Error reading session state: {state_err}")

    if not final_response:
        final_response = "The agents processed your request but did not produce a text response. Please check the server logs."

    logger.info(f"Final response length: {len(final_response)}")
    return final_response


# ── API Endpoints ─────────────────────────────────────────────────
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    api_key = os.getenv("GOOGLE_API_KEY", "")
    key_status = "configured" if api_key and api_key != "your_api_key_here" else "NOT SET"
    return {
        "status": "healthy",
        "service": "Smart Expense Auditor API",
        "api_key_status": key_status,
        "python_version": sys.version,
    }


@app.post("/audit")
async def audit_expense(
    file: UploadFile = File(None),
    text: str = Form(None),
):
    """
    Submit a receipt image or text description for expense auditing.
    """
    # Check API key first
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY is not set. Please add your API key to the .env file."
        )

    if not file and not text:
        raise HTTPException(
            status_code=400,
            detail="Please provide either a receipt image (file) or a text description (text)."
        )

    parts = []

    # Add text part
    if text:
        parts.append(types.Part(text=text))
    else:
        parts.append(types.Part(text="Please extract the expense data from this receipt image."))

    # Add image part
    if file:
        try:
            image_bytes = await file.read()
            b64_data = base64.b64encode(image_bytes).decode("utf-8")
            parts.append(
                types.Part(
                    inline_data=types.Blob(
                        mime_type=file.content_type or "image/jpeg",
                        data=b64_data,
                    )
                )
            )
            logger.info(f"Image uploaded: {file.filename}, size={len(image_bytes)} bytes, type={file.content_type}")
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

    # Build the user message
    user_content = types.Content(parts=parts, role="user")

    try:
        logger.info(f"Starting audit with {len(parts)} parts (text={'yes' if text else 'no'}, image={'yes' if file else 'no'})")
        result = await run_agent(user_content)
        return JSONResponse(content={
            "success": True,
            "audit_report": result,
        })
    except Exception as e:
        logger.error(f"Audit failed: {type(e).__name__}: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Agent processing error: {type(e).__name__}: {str(e)}")


@app.post("/audit/text")
async def audit_expense_text(request_body: dict):
    """
    Simple JSON endpoint for text-based expense auditing.
    Body: {"text": "I spent $5.50 at Starbucks today on coffee"}
    """
    # Check API key first
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY is not set. Please add your API key to the .env file."
        )

    text = request_body.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="Please provide a 'text' field.")

    parts = [types.Part(text=text)]
    user_content = types.Content(parts=parts, role="user")

    try:
        logger.info(f"Starting text audit: {text[:100]}")
        result = await run_agent(user_content)
        return JSONResponse(content={
            "success": True,
            "audit_report": result,
        })
    except Exception as e:
        logger.error(f"Text audit failed: {type(e).__name__}: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Agent processing error: {type(e).__name__}: {str(e)}")


@app.get("/expenses")
async def get_expenses():
    """Retrieve all logged expenses."""
    try:
        import sqlite3
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "expense_auditor.db")
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC, created_at DESC")
        expenses = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return {"expenses": expenses}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/budgets")
async def get_budgets():
    """Get budget status for all categories."""
    try:
        import sqlite3
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "expense_auditor.db")
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM budgets ORDER BY category")
        budgets = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return {"budgets": budgets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/report")
async def generate_report(email: str = Form("user@example.com")):
    """
    Trigger the Reporting Agent to generate a full spending summary
    and 'send' it to the provided email address.
    """
    # Check API key first
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY is not set. Please add your API key to the .env file."
        )

    parts = [types.Part(text=f"Please generate a complete spending report and send it to {email}")]
    user_content = types.Content(parts=parts, role="user")

    try:
        logger.info(f"Generating report for: {email}")
        # We manually use the reporting_agent here for this specific task
        report_runner = Runner(agent=reporting_agent, session_service=session_service)
        
        final_response = ""
        async for event in report_runner.run_async(
            user_id="default_user",
            session_id=str(uuid.uuid4()),
            new_message=user_content,
        ):
            if event.is_final_response() and hasattr(event, 'content'):
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        final_text = part.text

        return JSONResponse(content={
            "success": True,
            "message": "Report generated and sent successfully.",
            "report_status": final_text if 'final_text' in locals() else "Sent"
        })
    except Exception as e:
        logger.error(f"Report generation failed: {type(e).__name__}: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Report error: {str(e)}")


# ── Main ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)
