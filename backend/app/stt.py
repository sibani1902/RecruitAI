import os
import requests
import whisper
from pathlib import Path

# Load whisper model globally so it's only loaded once when the module imports
# We use the 'base' model for decent accuracy and speed. Can be upgraded to 'small' or 'medium'.
try:
    print("Loading Whisper model (tiny for speed)...")
    model = whisper.load_model("tiny")
    print("Whisper model loaded successfully.")
except Exception as e:
    print(f"Failed to load Whisper model: {e}")
    model = None

TEMP_DIR = Path("temp_audio")
TEMP_DIR.mkdir(exist_ok=True)

async def download_twilio_audio(recording_url: str, call_sid: str) -> str:
    """
    Downloads the audio recording from Twilio and saves it locally.
    Twilio recordings are typically in .wav or .mp3 format, but usually accessible via the URL.
    """
    try:
        # Twilio Recording URLs need to be accessed. 
        # If it's a secure URL, you might need to pass auth: auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        # But for public webhook testing we assume the URL is directly accessible or appended with .wav
        
        # Append .wav to ensure we get a wav file
        url = f"{recording_url}.wav"
        
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        
        response = requests.get(url, auth=(account_sid, auth_token))
        response.raise_for_status()
        
        filepath = TEMP_DIR / f"{call_sid}_raw.wav"
        with open(filepath, "wb") as f:
            f.write(response.content)
            
        return str(filepath)
    except Exception as e:
        print(f"Error downloading audio from Twilio: {e}")
        return ""

def safe_remove(filepath: str):
    """Safely remove a file, ignoring errors if locked (Windows)."""
    try:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
    except Exception as e:
        print(f"DEBUG: Could not remove {filepath}: {e}")

async def transcribe_audio(recording_url: str, call_sid: str) -> str:
    """
    Main function to download, process, and transcribe audio.
    """
    if not model:
        return "Error: Whisper model not loaded"
        
    # 1. Download
    raw_filepath = await download_twilio_audio(recording_url, call_sid)
    if not raw_filepath:
        return ""
        
    # 2. Transcribe with Whisper (Directly on raw file)
    try:
        import time
        start_time = time.time()
        print(f"DEBUG: Starting Whisper tiny transcription...")
        
        # Whisper can handle raw Twilio wav/mp3 files without pydub conversion
        result = model.transcribe(raw_filepath, fp16=False)
        text = result.get("text", "").strip()
        
        duration = time.time() - start_time
        print(f"DEBUG: Whisper transcription took {duration:.2f} seconds.")
        
        # 3. Clean up
        safe_remove(raw_filepath)
            
        return text
    except Exception as e:
        print(f"Error transcribing audio: {e}")
        safe_remove(raw_filepath)
        return ""
