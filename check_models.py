import os
from dotenv import load_dotenv
from google import genai
import traceback

load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

try:
    client = genai.Client(api_key=api_key)
    print("Checking available models...")
    models = client.models.list()
    for m in models:
        print(f" - {m.name}")
except Exception as e:
    print(f"Error checking models: {e}")
    traceback.print_exc()
