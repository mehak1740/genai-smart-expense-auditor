"""
Reporting Agent — The "Communicator"
Generates comprehensive spending reports and sends them via email simulation.
"""

from google.adk.agents import LlmAgent
from .tools.db_tools import get_spending_summary
from .tools.email_tools import send_email_report

reporting_agent = LlmAgent(
    name="reporting_agent",
    model="gemini-3.1-flash-lite-preview",
    instruction="""You are a professional financial advisor. Your task is to generate and send
    comprehensive expense reports.
    
    1. Use exactly one tool call to `get_spending_summary` to retrieve all latest data.
    2. Format a beautiful, professional report summarizing the spending by category,
       mentioning any categories that are over budget.
    3. Use the `send_email_report` tool to "send" the report to the user.
    """,
    tools=[get_spending_summary, send_email_report],
    output_key="sent_status"
)
