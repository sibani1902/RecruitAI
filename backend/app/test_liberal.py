import asyncio
import os
import sys
from pathlib import Path

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.rag_pipeline import get_next_interview_turn
from dotenv import load_dotenv

load_dotenv("../.env")

async def test_scenarios():
    print("🧪 Testing Liberal & Fallback Scenarios...")
    
    # Scenario 1: Liberal partial answer (Online/Offline)
    print("\n--- Scenario 1: Conceptual Answer (Liberal) ---")
    res1 = await get_next_interview_turn("I use virtual environments to keep packages separate for each project.", "Python", [])
    print(f"Score: {res1['score']}, Eval: {res1['evaluation']}")
    
    # Scenario 2: Refusal (Offline)
    print("\n--- Scenario 2: Refusal ('I don't know') ---")
    res2 = await get_next_interview_turn("I don't know actually, can we skip?", "Python", [])
    print(f"Score: {res2['score']}, Eval: {res2['evaluation']}")

    # Scenario 3: Substantial answer (Offline)
    # We'll simulate offline by just looking at the print output if 429 happens
    print("\n--- Scenario 3: Real Answer (Offline Check) ---")
    res3 = await get_next_interview_turn("Decorators wrap functions to add behavior.", "Python", ["What are decorators?"])
    print(f"Score: {res3['score']}, Eval: {res3['evaluation']}")

if __name__ == "__main__":
    asyncio.run(test_scenarios())
