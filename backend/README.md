# Customer AI Voice Calling System for Recruitment (Backend)

This is the backend for the AI recruiter calling system. It uses FastAPI, Twilio for voice, local OpenAI Whisper for speech-to-text, ElevenLabs for text-to-speech, and Rasa for NLP and conversational logic.

## Prerequisites
- Python 3.9+ installed
- Local MongoDB running on port 27017 (`mongodb://localhost:27017`)
- Twilio Account (SID, Auth Token, and a Phone Number)
- ElevenLabs API Key
- ngrok installed for exposing local servers to Twilio webhooks

## Step-by-Step Setup & Running Guide

### 1. Install Dependencies
Open a terminal in the `backend` directory and run:

```bash
# 1. Install main backend requirements
pip install -r requirements.txt

# 2. Install httpx (for Rasa communication)
pip install httpx

# 3. Install openai-whisper (local Speech-to-Text)
pip install openai-whisper

# 4. Install Rasa (NLP Engine)
pip install rasa
```

### 2. Configure Environment Variables
Make sure your `.env` file in the `backend` directory has the following variables set correctly:
```env
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_twilio_number

ELEVENLABS_API_KEY=your_elevenlabs_api_key

MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=recruitment_ai

RASA_SERVER_URL=http://localhost:5005

PORT=8000
ENVIRONMENT=development
JWT_SECRET_KEY=your_secure_hex_key
```

### 3. Exposing your Localhost to the Internet (Ngrok)
Twilio needs a public URL to access your local webhooks. Use `ngrok` to tunnel your local port 8000:
1. Open a new terminal.
2. Run `ngrok http --domain=unscrubbed-stressedly-jeniffer.ngrok-free.dev 8000`
3. The `BASE_URL` in your `.env` is already set to `https://unscrubbed-stressedly-jeniffer.ngrok-free.dev`.
5. Go to your Twilio console and configure your phone number's Webhook URL to point to this ngrok URL (or the backend will initiate the call using this BASE_URL automatically).

### 4. Train and Start Rasa NLP Engine
Rasa handles the logic of figuring out what the candidate is saying and what to ask next.

1. Open a new terminal.
2. Navigate into the Rasa directory: `cd rasa_model`
3. Activate the virtual environment: `.\rasa_venv\Scripts\Activate.ps1`
4. Train the model:
   ```bash
   rasa train
   ```
5. Start the Rasa server with the REST API enabled:
   ```bash
   rasa run --enable-api
   ```
Keep this terminal open. Rasa will now listen on `http://localhost:5005`.

### 5. Start the Application Backend
Now, you can start the main FastAPI backend.

1. Open a new terminal in the root `backend/app` directory.
2. Activate the virtual environment: `.\venv\Scripts\Activate.ps1`
3. Run the Uvicorn server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
*(Note: Do not run `python main.py` as it may fail depending on your python environment. Use the uvicorn command).*
Your backend is now running on `http://localhost:8000`.

## Testing the System
To initiate a call to a candidate, send a POST request with the candidate's ID and phone number to the API:

```bash
curl -X 'POST' \
  'http://localhost:8000/api/call/initiate/YOUR_CANDIDATE_ID?phone_number=%2B1234567890' \
  -H 'accept: application/json' \
  -d ''
```

The system will:
1. Call the candidate using Twilio.
2. Speak to the candidate via ElevenLabs TTS.
3. Record their answer and transcribe it using Whisper.
4. Send the text to Rasa to get the next AI prompt.
5. Extract skills, experience, and availability, saving it to MongoDB.
