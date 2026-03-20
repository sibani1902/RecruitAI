import os
import uuid
import hashlib
from pathlib import Path
from elevenlabs import VoiceSettings, ElevenLabs

# Initialize ElevenLabs Client globally
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
client = None
if ELEVENLABS_API_KEY and ELEVENLABS_API_KEY != "your_elevenlabs_api_key":
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

# Define path for saving temporary and cached audio files
APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
AUDIO_DIR = BACKEND_DIR / "static" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Select a voice ID from ElevenLabs
DEFAULT_VOICE_ID = "EXAVITQu4vr4xnSDxMaL" # Bella (default)

async def generate_speech(text: str) -> str:
    """
    Generate speech using ElevenLabs API with caching.
    Returns the public-facing URL path for the generated audio.
    """
    if not text:
        return ""
        
    # Generate a unique hash for the text to use as a cache key
    text_hash = hashlib.md5(text.strip().encode('utf-8')).hexdigest()
    filename = f"cached_{text_hash}.mp3"
    filepath = AUDIO_DIR / filename
    
    # Check if we already have this audio cached
    if filepath.exists():
        # print(f"DEBUG: Using cached audio for: {text[:20]}...")
        return f"/static/audio/{filename}"

    if not client:
        print("DEBUG: ElevenLabs API key not configured properly. Skipping TTS.")
        return ""
        
    try:
        import time
        start_time = time.time()
        
        # Generate the audio stream using Turbo v2.5 for speed
        print(f"DEBUG: Calling ElevenLabs API for: {text[:30]}...")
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
        
        # Save to file
        with open(filepath, "wb") as f:
            for chunk in audio_generator:
                if chunk:
                    f.write(chunk)
        
        duration = time.time() - start_time
        print(f"DEBUG: TTS Generation took {duration:.2f} seconds.")
                    
        return f"/static/audio/{filename}"
    except Exception as e:
        print(f"Error generating speech from ElevenLabs: {e}")
        return ""
