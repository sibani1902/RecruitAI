import motor.motor_asyncio
import os
import asyncio
from dotenv import load_dotenv

load_dotenv("../.env")

async def run():
    MONGODB_URL = os.getenv("MONGODB_URL")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME")
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    
    # Get LATEST sibani
    candidate = await db.candidates.find_one({"name": {"$regex": "sibani", "$options": "i"}}, sort=[("_id", -1)])
    
    if not candidate:
        print("Sibani not found.")
        return

    print(f"\nCandidate: {candidate.get('name')}")
    print(f"Status: {candidate.get('screening_result')}")
    print(f"Stats: {candidate.get('tech_questions_correct')} / {candidate.get('tech_questions_asked')}")
    
    print("\nTRANSCRIPT:")
    for m in candidate.get('call_transcript', []):
        print(f"[{m.get('role').upper()}]: {m.get('message')}")

if __name__ == "__main__":
    asyncio.run(run())
