import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from motor.motor_asyncio import AsyncIOMotorClient

from dotenv import load_dotenv
load_dotenv("../.env")

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "recruitment_ai")

# Database client instance
client: AsyncIOMotorClient = None
db: Any = None

def get_db():
    return db

async def connect_to_mongo():
    global client, db
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    print(f"Connected to MongoDB at {MONGODB_URL}, DB: {MONGODB_DB_NAME}")

async def close_mongo_connection():
    global client
    if client:
        client.close()
        print("Closed MongoDB connection")

# --- Schemas ---

class ExtractedInfo(BaseModel):
    experience: Optional[str] = None
    skills: Optional[str] = None
    availability: Optional[str] = None
    domain: Optional[str] = None

class CallMessage(BaseModel):
    role: str # 'ai' or 'candidate'
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CandidateModel(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    call_status: str = "pending" # pending, in-progress, completed, failed
    conversation_state: str = "GREETING"
    tech_questions_asked: int = 0
    tech_questions_correct: int = 0
    last_domain: Optional[str] = None
    call_transcript: List[CallMessage] = []
    call_duration_seconds: int = 0
    call_start: Optional[datetime] = None
    call_end: Optional[datetime] = None
    last_call_timestamp: Optional[datetime] = None
    extracted_info: ExtractedInfo = ExtractedInfo()
    screening_result: str = "pending" # passed, failed, pending
    interview_scheduled_time: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class CandidateUpdateModel(BaseModel):
    call_status: Optional[str] = None
    conversation_state: Optional[str] = None
    tech_questions_asked: Optional[int] = None
    tech_questions_correct: Optional[int] = None
    last_domain: Optional[str] = None
    call_duration_seconds: Optional[int] = None
    call_start: Optional[datetime] = None
    call_end: Optional[datetime] = None
    last_call_timestamp: Optional[datetime] = None
    screening_result: Optional[str] = None
    extracted_info: Optional[ExtractedInfo] = None
    interview_scheduled_time: Optional[str] = None
    screening_report: Optional[str] = None

# --- Database Operations ---

async def create_candidate(candidate_data: dict) -> str:
    candidate = CandidateModel(**candidate_data)
    result = await db.candidates.insert_one(candidate.dict(by_alias=True))
    return str(result.inserted_id)

async def get_all_candidates() -> List[dict]:
    candidates = []
    cursor = db.candidates.find({}).sort("created_at", -1)
    async for document in cursor:
        document["_id"] = str(document["_id"])
        candidates.append(document)
    return candidates

async def get_candidate(candidate_id: str) -> Optional[dict]:
    from bson import ObjectId
    try:
        # Check if candidate_id is a valid ObjectId
        if not ObjectId.is_valid(candidate_id):
            print(f"DEBUG: Invalid ObjectId requested: {candidate_id}")
            return None
            
        candidate = await db.candidates.find_one({"_id": ObjectId(candidate_id)})
        if candidate:
            candidate["_id"] = str(candidate["_id"])
        return candidate
    except Exception as e:
        print(f"DEBUG: Error in get_candidate: {e}")
        return None

async def update_candidate(candidate_id: str, update_data: dict, operator: str = "$set") -> bool:
    from bson import ObjectId
    try:
        if not ObjectId.is_valid(candidate_id):
            return False
            
        update_data["updated_at"] = datetime.utcnow()
        result = await db.candidates.update_one(
            {"_id": ObjectId(candidate_id)},
            {operator: update_data}
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"DEBUG: Error in update_candidate: {e}")
        return False

async def delete_candidate(candidate_id: str) -> bool:
    from bson import ObjectId
    try:
        result = await db.candidates.delete_one({"_id": ObjectId(candidate_id)})
        return result.deleted_count > 0
    except Exception:
        return False

async def append_to_transcript(candidate_id: str, role: str, message: str) -> bool:
    """Appends a single message to the candidate's call transcript array."""
    from bson import ObjectId
    try:
        if not ObjectId.is_valid(candidate_id):
            return False
            
        msg = CallMessage(role=role, message=message)
        result = await db.candidates.update_one(
            {"_id": ObjectId(candidate_id)},
            {
                "$push": {"call_transcript": msg.dict()},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"DEBUG: Error in append_to_transcript: {e}")
        return False
        
async def get_analytics() -> dict:
    total_candidates = await db.candidates.count_documents({})
    
    passed_count = await db.candidates.count_documents({"screening_result": "passed"})
    failed_count = await db.candidates.count_documents({"screening_result": "failed"})
    pending_count = await db.candidates.count_documents({"screening_result": "pending"})
    
    completed_calls = await db.candidates.count_documents({"call_status": "completed"})
    pending_calls = await db.candidates.count_documents({"call_status": "pending"})
    
    pass_rate = 0
    if (passed_count + failed_count) > 0:
        pass_rate = round((passed_count / (passed_count + failed_count)) * 100, 1)

    return {
        "total_candidates": total_candidates,
        "pass_rate": pass_rate,
        "screening_results": {
            "passed": passed_count,
            "failed": failed_count,
            "pending": pending_count
        },
        "call_status": {
            "completed": completed_calls,
            "pending": pending_calls
        }
    }

async def generate_report_file(candidate_id: str, file_format: str = "pdf"):
    """Generate a downloadable report in PDF or TXT format."""
    candidate = await get_candidate(candidate_id)
    if not candidate:
        return None
    
    name = candidate.get("name", "Unknown")
    phone = candidate.get("phone", "Unknown")
    domain = candidate.get("last_domain", "Not set")
    exp = candidate.get("extracted_info", {}).get("experience", "0")
    status = candidate.get("call_status", "pending")
    result = candidate.get("screening_result", "pending")
    date = candidate.get("last_call_timestamp")
    date_str = date.strftime("%d %B %Y") if date else "N/A"
    duration = candidate.get("call_duration_seconds", 0)
    
    transcript = candidate.get("call_transcript", [])
    
    if file_format == "pdf":
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, f"Recruitment AI Screening Report - {name}", ln=True, align="C")
        pdf.ln(10)
        
        pdf.set_font("Arial", "", 12)
        pdf.cell(0, 10, f"Phone: {phone}", ln=True)
        pdf.cell(0, 10, f"Domain: {domain}", ln=True)
        pdf.cell(0, 10, f"Experience: {exp} years", ln=True)
        pdf.cell(0, 10, f"Date: {date_str}", ln=True)
        pdf.cell(0, 10, f"Duration: {duration} seconds", ln=True)
        pdf.cell(0, 10, f"Result: {result.upper()}", ln=True)
        pdf.ln(10)
        
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Conversation Transcript:", ln=True)
        pdf.ln(5)
        
        pdf.set_font("Arial", "", 10)
        for msg in transcript:
            speaker = "AI" if msg["role"] == "ai" else "Candidate"
            text = msg["message"]
            pdf.write(5, f"{speaker}: {text}\n\n")
            
        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(tmp.name)
        return tmp.name
        
    else: # TXT
        content = f"Recruitment AI Screening Report - {name}\n"
        content += "="*40 + "\n"
        content += f"Phone: {phone}\n"
        content += f"Domain: {domain}\n"
        content += f"Experience: {exp} years\n"
        content += f"Date: {date_str}\n"
        content += f"Duration: {duration} seconds\n"
        content += f"Result: {result.upper()}\n\n"
        content += "Conversation Transcript:\n"
        content += "-"*25 + "\n"
        
        for msg in transcript:
            speaker = "AI" if msg["role"] == "ai" else "Candidate"
            content += f"{speaker}: {msg['message']}\n\n"
            
        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8")
        tmp.write(content)
        tmp.close()
        return tmp.name
    
async def generate_screening_report(candidate_id: str) -> str:
    """
    Analyzes the transcript and extracted info to generate a short report.
    """
    candidate = await get_candidate(candidate_id)
    if not candidate:
        return "Candidate not found."
    
    transcript = candidate.get("call_transcript", [])
    info = candidate.get("extracted_info", {})
    
    report = f"--- Screening Report for {candidate.get('name')} ---\n"
    report += f"Status: {candidate.get('screening_result')}\n"
    report += f"Domain: {info.get('domain', 'Not specified')}\n"
    report += f"Experience: {info.get('experience', 'Not specified')} years\n"
    report += f"Skills: {info.get('skills', 'Not specified')}\n"
    report += "\nBrief Transcript Summary:\n"
    
    # Simple summary of the conversation
    for msg in transcript[-6:]: # Last 6 messages
        role = "AI" if msg.get("role") == "ai" else "Candidate"
        text = msg.get("message", "")
        report += f"{role}: {text[:50]}...\n"
        
    # Store the report
    await update_candidate(candidate_id, {"screening_report": report})
    return report
