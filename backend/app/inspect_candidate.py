import motor.motor_asyncio
import os
import asyncio
from dotenv import load_dotenv

load_dotenv("../.env")

async def check_candidate():
    MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "recruitment_ai")
    
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    
    candidate = await db.candidates.find_one({"name": {"$regex": "sibani", "$options": "i"}})
    
    if candidate:
        import json
        from bson import json_util
        print(json.dumps(json.loads(json_util.dumps(candidate)), indent=2))
    else:
        print("Candidate 'sibani' not found.")

if __name__ == "__main__":
    asyncio.run(check_candidate())
