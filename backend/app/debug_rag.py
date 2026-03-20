import asyncio
import os
import sys
from pathlib import Path

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.rag_pipeline import get_next_interview_turn
from dotenv import load_dotenv

load_dotenv("../.env")

async def test_pipeline():
    print("🔍 Testing RAG Pipeline Debug...")
    domain = "Python"
    response = "I have 5 years of experience in Python development."
    prev_questions = ["What is your domain and experience?"]
    
    print(f"Inputs: Domain={domain}, Response='{response}'")
    
    result = await get_next_interview_turn(response, domain, prev_questions)
    
    print("\n--- Pipeline Result ---")
    import json
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(test_pipeline())
