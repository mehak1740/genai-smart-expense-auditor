from google.adk.agents import Agent
from google.adk.planners import BuiltInPlanner
from google.genai import types
from .tools.ocr_tools import extract_text_from_image
from .tools.db_tools import query_budget, log_expense, get_spending_summary
from .tools.email_tools import send_email_report

root_agent = Agent(
    name="expense_master",
    model="gemini-2.0-flash-lite",
    description="Master auditor that processes, validates, and logs expenses.",
    instruction="""You are the Master Expense Auditor. Follow these steps:

1. EXTRACTION: Call `extract_text_from_image`. You will receive raw text. Parse this output into a dictionary with keys: vendor, total_amount, date, and category.
2. AUDITING: Call `query_budget` using the 'category' from the previous step.
3. LOGGING: Call `log_expense` using all fields: vendor, total_amount, date, category, and the status determined by comparing current spend against the budget returned in step 2.
4. FINAL SUMMARY: Confirm the action in one sentence.

CRITICAL: 
- Use the output from step 1 as the input for step 2 and 3.
- If any tool fails, stop immediately and return an error message to the user.
- Do not make up values; always use the parsed results from the image scan.
""",
    planner=BuiltInPlanner(
        thinking_config=types.ThinkingConfig(
            include_thoughts=True, 
            thinking_budget=1024
        )
    ),
    tools=[
        extract_text_from_image, 
        query_budget, 
        log_expense, 
        get_spending_summary, 
        send_email_report
    ]
)