from google.adk.agents import Agent
from google.adk.planners import BuiltInPlanner
from google.genai import types
from .vision_agent import vision_agent
from .auditor_agent import auditor_agent

# The Manager now uses BuiltInPlanner for autonomous decision making.
# It can dynamically decide whether it needs to scan a receipt first
# or check a budget, based on user input.
root_agent = Agent(
    name="expense_manager",
    model="gemini-2.0-flash",
    description="Smart Expense Auditor that decides how to handle expense requests autonomously.",
    instruction="""You are the lead coordinator for the Smart Expense Auditor system.
    Your goal is to help users manage their expenses by extracting data from visual or textual inputs and auditing them against their budget.
    
    1. If the user provides a receipt or an expense description, use the vision_agent to scan it.
    2. Once you have the extracted data, use the auditor_agent to check the budget and log the entry.
    3. Always end by providing a clear summary of the audit result to the user.
    """,
    planner=BuiltInPlanner(
        thinking_config=types.ThinkingConfig(include_thoughts=True, thinking_budget=1024)
    ),
    sub_agents=[vision_agent, auditor_agent]
)
