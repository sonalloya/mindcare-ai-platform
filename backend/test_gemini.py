import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
print(f"Using API Key: {api_key}")

try:
    genai.configure(api_key=api_key)
    print("Model configured. Fetching available models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
