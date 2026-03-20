import os
import asyncio
import hashlib
from pathlib import Path
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv

load_dotenv("../.env")

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
client = None
if ELEVENLABS_API_KEY and ELEVENLABS_API_KEY != "your_elevenlabs_api_key":
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

# Define path for saving cached audio files
APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
AUDIO_DIR = BACKEND_DIR / "static" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_VOICE_ID = "EXAVITQu4vr4xnSDxMaL" # Bella

COMMON_RESPONSES = {
    "GREETING": "Hello, this is the AI recruitment assistant calling regarding your job application.",
    "CHECK_AVAILABILITY": "Are you available right now for a short screening interview?",
    "ASK_DOMAIN": "Which domain did you apply for? For example Python, Data Science, Web Development.",
    "ASK_EXPERIENCE": "How many years of experience do you have?",
    "SCHEDULE": "Great. Your walk-in interview has been scheduled. Our HR team will contact you.",
    "REJECT": "Thank you for your time. Unfortunately you did not meet the screening criteria.",
    "ERROR": "I'm sorry, there was a technical issue. Our HR team will contact you shortly.",
    "PYTHON_Q1": "What is Python used for?",
    "PYTHON_Q2": "What is a list?",
    "PYTHON_Q3": "What is a function?",
    "DATA_SCIENCE_Q1": "What is machine learning?",
    "DATA_SCIENCE_Q2": "What is a dataframe?",
    "DATA_SCIENCE_Q3": "What is regression?",
    "WEB_DEV_Q1": "What is HTML?",
    "WEB_DEV_Q2": "What is an API?",
    "WEB_DEV_Q3": "What is CSS?",
}

async def generate_and_save(text: str):
    if not client:
        print(f"Skipping: {text[:20]}... (No API Key)")
        return
        
    text_hash = hashlib.md5(text.strip().encode('utf-8')).hexdigest()
    filename = f"cached_{text_hash}.mp3"
    filepath = AUDIO_DIR / filename
    
    if filepath.exists():
        print(f"Already exists: {text[:20]}...")
        return

    try:
        print(f"Generating: {text[:30]}...")
        audio_generator = client.text_to_speech.convert(
            voice_id=DEFAULT_VOICE_ID,
            output_format="mp3_44100_128",
            text=text,
            model_id="eleven_turbo_v2_5",
            voice_settings=VoiceSettings(
                stability=0.5,
                similarity_boost=0.75,
                style=0.0,
                use_speaker_boost=True
            )
        )
        
        with open(filepath, "wb") as f:
            for chunk in audio_generator:
                if chunk:
                    f.write(chunk)
        print(f"Saved to {filename}")
    except Exception as e:
        print(f"Error generating '{text[:20]}': {e}")

async def main():
    if not client:
        print("ERROR: ElevenLabs API key not found in .env")
        return
    
    tasks = [generate_and_save(text) for text in COMMON_RESPONSES.values()]
    await asyncio.gather(*tasks)
    print("Pre-generation complete.")

if __name__ == "__main__":
    asyncio.run(main())
