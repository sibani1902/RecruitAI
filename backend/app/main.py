from dotenv import load_dotenv
load_dotenv("../.env")

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from api.voice_routes import router as twilio_router
from api.candidate_routes import router as api_router
from database import connect_to_mongo, close_mongo_connection

app = FastAPI(title="Recruitment AI Caller", version="1.0.0")

# Set up CORS for React dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static folder for Twilio to access generated audio files
import os
from pathlib import Path

# Get the absolute path to the backend directory (one level up from app)
BACKEND_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BACKEND_DIR / "static"
os.makedirs(STATIC_DIR / "audio", exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.include_router(twilio_router)
app.include_router(api_router, prefix="/api")

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

@app.get("/")
def read_root():
    return {"message": "Welcome to Customer AI Voice Calling System API"}
