import motor.motor_asyncio
import os
import asyncio
from dotenv import load_dotenv

load_dotenv("../.env")

async def run():
    MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "recruitment_ai")
    
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    
    candidate = await db.candidates.find_one({"name": {"$regex": "sibani", "$options": "i"}})
    
    print("\nTRANSCRIPT:")
    for m in candidate.get('call_transcript', []):
        print(f"[{m.get('role').upper()}]: {m.get('message')}")
        
    print(f"\nStats:")
    print(f"Correct: {candidate.get('tech_questions_correct')}")
    print(f"Asked: {candidate.get('tech_questions_asked')}")
    print(f"Result: {candidate.get('screening_result')}")
    print(f"Final Score: {candidate.get('tech_questions_correct', 0) / (candidate.get('tech_questions_asked', 1))}")

if __name__ == "__main__":
    asyncio.run(run())
