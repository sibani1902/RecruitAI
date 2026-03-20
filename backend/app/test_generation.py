import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv("../.env")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

try:
    print("Testing models/gemini-2.0-flash...")
    model = genai.GenerativeModel("models/gemini-2.0-flash")
    response = model.generate_content("Generate a comprehensive interview knowledge base for the domain: Python.")
    print("Success! Response length:", len(response.text))
except Exception as e:
    print("\n\n--- ERROR DETAILS ---")
    print(repr(e))
    # Provide the detailed error instead of just the top level string
    if hasattr(e, 'details'):
        print(e.details)
    print("---------------------\n\n")
