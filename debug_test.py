"""Debug script to test the ADK agent pipeline directly."""
import asyncio
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

print(f"Python version: {sys.version}")
print(f"API Key set: {bool(os.getenv('GOOGLE_API_KEY', ''))}")
print(f"API Key prefix: {os.getenv('GOOGLE_API_KEY', '')[:15]}...")
print("-" * 60)

async def test_agent():
    try:
        print("[1] Importing ADK modules...")
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        from google.genai import types
        print("    OK")

        print("[2] Importing root_agent...")
        from expense_manager import root_agent
        print(f"    OK - Agent: {root_agent.name}")
        print(f"    Sub-agents: {[a.name for a in root_agent.sub_agents]}")

        print("[3] Creating Runner...")
        session_service = InMemorySessionService()
        runner = Runner(
            agent=root_agent,
            app_name="test_app",
            session_service=session_service,
        )
        print("    OK")

        print("[4] Creating session...")
        session = await session_service.create_session(
            app_name="test_app",
            user_id="test_user",
            session_id="test_session_1",
        )
        print(f"    OK - Session: {session.id if hasattr(session, 'id') else session}")

        print("[5] Building user message...")
        user_content = types.Content(
            parts=[types.Part(text="I spent $5.50 at Starbucks today on a latte")],
            role="user",
        )
        print(f"    OK - Parts: {len(user_content.parts)}")

        print("[6] Running agent pipeline...")
        print("    (this calls Gemini API - may take 10-30 seconds)")
        
        event_count = 0
        final_text = ""
        
        async for event in runner.run_async(
            user_id="test_user",
            session_id="test_session_1",
            new_message=user_content,
        ):
            event_count += 1
            author = getattr(event, 'author', 'unknown')
            is_final = event.is_final_response() if hasattr(event, 'is_final_response') else 'N/A'
            
            # Get text content if any
            text_preview = ""
            if hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts') and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            text_preview = part.text[:150]
                        if hasattr(part, 'function_call') and part.function_call:
                            text_preview = f"[TOOL CALL: {part.function_call.name}({dict(part.function_call.args) if part.function_call.args else {}})]"
                        if hasattr(part, 'function_response') and part.function_response:
                            text_preview = f"[TOOL RESPONSE: {str(part.function_response.response)[:100]}]"
            
            print(f"    Event #{event_count}: author={author}, is_final={is_final}")
            if text_preview:
                print(f"      Content: {text_preview}")
            
            if hasattr(event, 'is_final_response') and event.is_final_response():
                if hasattr(event, 'content') and event.content and hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            final_text += part.text

        print(f"\n[7] Pipeline complete! Total events: {event_count}")
        
        if final_text:
            print(f"\n--- FINAL RESPONSE ---")
            print(final_text[:500])
            print("--- END ---")
        else:
            print("\n[WARNING] No final text response collected!")
            # Check session state
            session = await session_service.get_session(
                app_name="test_app",
                user_id="test_user", 
                session_id="test_session_1",
            )
            if session and hasattr(session, 'state'):
                print(f"\nSession state keys: {list(session.state.keys()) if session.state else 'empty'}")
                for key in ['extracted_expense', 'audit_report']:
                    val = session.state.get(key, None)
                    if val:
                        print(f"  {key}: {str(val)[:300]}")
        
        print("\n[SUCCESS] Agent pipeline works!")
        
    except Exception as e:
        print(f"\n[ERROR] {type(e).__name__}: {str(e)}")
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_agent())
