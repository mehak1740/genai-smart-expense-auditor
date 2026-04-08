from google.adk.agents import Agent
from google.adk.planners import BuiltInPlanner
from google.genai import types
from .tools.ocr_tools import extract_text_from_image
from .tools.db_tools import query_budget, log_expense, get_spending_summary
from .tools.email_tools import send_email_report

# MASTER AGENT (TURBO MODE V2)
# Using BuiltInPlanner to ensure it actually uses tools in sequence.
root_agent = Agent(
    name="expense_master",
    model="gemini-2.0-flash-lite",
    description="Consolidated auditor that extracts, audits, and logs expenses in one turn.",
    instruction="""You are the Master Expense Auditor. You MUST follow these steps in order:

    1. EXTRACTION: Look at the provided image. Use `extract_text_from_image` to get raw text hints. 
       Identify: Vendor, Total Amount, Date (YYYY-MM-DD), and Category.
       
    2. AUDITING: Use `query_budget` for the identified category to check the current budget status.
    
    3. LOGGING: Use `log_expense` to save the transaction. Use one of these statuses:
       - 'APPROVED' if within budget.
       - 'WARNING' if over 80% of budget.
       - 'OVER_BUDGET' if limit reached.
    
    4. FINAL SUMMARY: Provide a friendly one-sentence summary of the result (e.g. '✅ Logged $85.00 for Handyman. Category: Healthcare. Status: APPROVED.').
    """,
    planner=BuiltInPlanner(
        thinking_config=types.ThinkingConfig(include_thoughts=True, thinking_budget=1024)
    ),
    tools=[extract_text_from_image, query_budget, log_expense, get_spending_summary, send_email_report]
)

# Keep reporting agent separate if needed for other tasks
from .reporting_agent import reporting_agent
