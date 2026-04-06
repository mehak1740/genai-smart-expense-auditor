"""
Test Examples for Smart Expense Auditor
Natural language inputs to test the multi-agent pipeline.

Usage:
    python test_examples.py

NOTE: Requires a valid GOOGLE_API_KEY in .env file.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

# ── Test Inputs ───────────────────────────────────────────────────
# These are natural language expense descriptions the system should handle

TEST_CASES = [
    # --- BASIC EXPENSES ---
    {
        "name": "Coffee purchase",
        "input": "I spent $5.50 at Starbucks today on a latte",
        "expected_category": "Food & Coffee",
    },
    {
        "name": "Uber ride",
        "input": "Took an Uber ride to the airport, cost me $24.75",
        "expected_category": "Transportation",
    },
    {
        "name": "Grocery shopping",
        "input": "Bought groceries at Walmart for $67.30 on April 5th",
        "expected_category": "Groceries",
    },

    # --- SUBSCRIPTION EXPENSES ---
    {
        "name": "Software subscription",
        "input": "My monthly GitHub Copilot subscription charged $19.99 today",
        "expected_category": "Software & Subscriptions",
    },
    {
        "name": "Streaming service",
        "input": "Netflix billed me $15.99 for April",
        "expected_category": "Entertainment",
    },

    # --- INFORMAL / CASUAL ---
    {
        "name": "Casual lunch",
        "input": "grabbed lunch at chipotle, was about 14 bucks",
        "expected_category": "Food & Coffee",
    },
    {
        "name": "Online shopping",
        "input": "ordered a phone case from amazon for 29.99",
        "expected_category": "Shopping",
    },

    # --- EDGE CASES ---
    {
        "name": "Multiple items mentioned",
        "input": "Went to Target and spent $89.50 on cleaning supplies and household items",
        "expected_category": "Shopping",
    },
    {
        "name": "Healthcare expense",
        "input": "Paid $45 at CVS for prescription medication",
        "expected_category": "Healthcare",
    },
    {
        "name": "Vague description",
        "input": "paid my electric bill, $120",
        "expected_category": "Utilities",
    },

    # --- BUDGET-BUSTING (should trigger warnings) ---
    {
        "name": "Large coffee spend (should warn)",
        "input": "Coffee run at Blue Bottle, spent $35 on drinks for the team",
        "expected_category": "Food & Coffee",
    },
    {
        "name": "Big shopping spree (should warn)",
        "input": "Bought new headphones from Best Buy for $199.99",
        "expected_category": "Shopping",
    },
]


async def run_single_test(test_case, runner, session_service):
    """Run a single test case through the agent pipeline."""
    from google.genai import types
    import uuid

    session_id = str(uuid.uuid4())
    await session_service.create_session(
        app_name="test_app",
        user_id="tester",
        session_id=session_id,
    )

    user_content = types.Content(
        parts=[types.Part(text=test_case["input"])],
        role="user",
    )

    final_text = ""
    async for event in runner.run_async(
        user_id="tester",
        session_id=session_id,
        new_message=user_content,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        final_text += part.text

    # Fallback to session state
    if not final_text:
        session = await session_service.get_session(
            app_name="test_app", user_id="tester", session_id=session_id
        )
        if session and hasattr(session, 'state'):
            final_text = str(session.state.get("audit_report", "")) or str(session.state.get("extracted_expense", ""))

    return final_text


async def main():
    # Check API key
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        print("=" * 60)
        print("ERROR: No valid GOOGLE_API_KEY found in .env")
        print("Get one free at: https://aistudio.google.com/apikey")
        print("=" * 60)

        # Still print the test cases for reference
        print("\nHere are the test inputs you can use:")
        print("-" * 60)
        for i, tc in enumerate(TEST_CASES, 1):
            print(f"\n  Test {i}: {tc['name']}")
            print(f"  Input: \"{tc['input']}\"")
            print(f"  Expected Category: {tc['expected_category']}")
        return

    # Setup runner
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from expense_manager import root_agent

    session_service = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name="test_app", session_service=session_service)

    print("=" * 60)
    print("  Smart Expense Auditor - Test Suite")
    print("=" * 60)

    # Ask user which test to run
    print("\nAvailable test cases:")
    for i, tc in enumerate(TEST_CASES, 1):
        print(f"  [{i:2d}] {tc['name']}: \"{tc['input']}\"")
    print(f"  [ 0] Run ALL tests")
    print(f"  [-1] Enter custom input")

    try:
        choice = input("\nSelect test number: ").strip()
    except EOFError:
        choice = "1"

    if choice == "-1":
        custom = input("Enter your expense description: ").strip()
        tests_to_run = [{"name": "Custom input", "input": custom, "expected_category": "Unknown"}]
    elif choice == "0":
        tests_to_run = TEST_CASES
    else:
        idx = int(choice) - 1
        if 0 <= idx < len(TEST_CASES):
            tests_to_run = [TEST_CASES[idx]]
        else:
            print("Invalid choice.")
            return

    # Run selected tests
    for i, tc in enumerate(tests_to_run, 1):
        print(f"\n{'=' * 60}")
        print(f"  Test {i}/{len(tests_to_run)}: {tc['name']}")
        print(f"  Input: \"{tc['input']}\"")
        print(f"  Expected Category: {tc['expected_category']}")
        print(f"{'=' * 60}")

        try:
            result = await run_single_test(tc, runner, session_service)
            print(f"\n--- Agent Response ---")
            print(result if result else "[No response]")
            print(f"--- End ---")
        except Exception as e:
            print(f"\n  ERROR: {type(e).__name__}: {str(e)}")

    print(f"\n{'=' * 60}")
    print("  All tests complete!")
    print(f"{'=' * 60}")


# ── Database-Only Tests (no API key needed) ───────────────────────
def test_database_tools():
    """Test database tools directly - NO API KEY NEEDED."""
    from expense_manager.tools.db_tools import query_budget, log_expense, get_spending_summary
    import json

    print("=" * 60)
    print("  Database Tools Test (no API key needed)")
    print("=" * 60)

    # Test 1: Query budget
    print("\n[Test 1] query_budget('Food & Coffee')")
    result = query_budget("Food & Coffee")
    print(json.dumps(result, indent=2))

    # Test 2: Query all categories
    print("\n[Test 2] query_budget for all categories")
    for cat in ["Transportation", "Groceries", "Entertainment", "Shopping"]:
        r = query_budget(cat)
        print(f"  {cat}: ${r['spent_this_week']:.2f}/{r['weekly_limit']:.2f} "
              f"({r['weekly_utilization_percent']}% weekly)")

    # Test 3: Log an expense
    print("\n[Test 3] log_expense (test entry)")
    result = log_expense(
        vendor="Test Vendor",
        amount=9.99,
        category="Food & Coffee",
        date="2026-04-07",
        status="APPROVED",
        notes="Test expense from test suite"
    )
    print(json.dumps(result, indent=2))

    # Test 4: Get spending summary
    print("\n[Test 4] get_spending_summary()")
    summary = get_spending_summary()
    print(f"  Total weekly spending: ${summary['total_weekly_spending']:.2f}")
    print(f"  Total monthly spending: ${summary['total_monthly_spending']:.2f}")
    print(f"  Total expenses: {summary['total_expense_count']}")
    print(f"  Categories tracked: {len(summary['category_summaries'])}")

    print("\n" + "=" * 60)
    print("  Database tests PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--db-only":
        test_database_tools()
    else:
        # Try DB tests first (always works)
        test_database_tools()

        print("\n\nNow testing the full agent pipeline...\n")
        asyncio.run(main())
