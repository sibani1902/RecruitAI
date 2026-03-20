from fastapi import APIRouter, Request, Form, BackgroundTasks
from fastapi.responses import Response
from twilio.twiml.voice_response import VoiceResponse, Gather
import os
import time
import traceback
from datetime import datetime
import re

from twilio.rest import Client
from tts import generate_speech
from nlp import send_message_to_rasa
from database import append_to_transcript, update_candidate, get_candidate, generate_screening_report
from rag.rag_pipeline import get_next_interview_turn

from dotenv import load_dotenv
load_dotenv("../.env")

router = APIRouter()

def clean_speech_result(text: str) -> str:
    """Clean candidate responses: remove noise, repeats, and corrupted characters."""
    if not text: return ""
    
    # Remove noise words
    noise_words = [r"\buh\b", r"\bum\b", r"\bah\b", r"\ber\b", r"\bhm\b"]
    for nw in noise_words:
        text = re.sub(nw, "", text, flags=re.IGNORECASE)
        
    # Remove repeated phrases/words (e.g. "yes yes yes" -> "yes")
    words = text.split()
    if not words: return ""
    
    cleaned_words = [words[0]]
    for i in range(1, len(words)):
        if words[i].lower() != words[i-1].lower():
            cleaned_words.append(words[i])
            
    # Remove corrupted non-ascii
    text = " ".join(cleaned_words)
    text = re.sub(r'[^\x00-\x7f]', r'', text)
    
    # Trim and double spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_twilio_client():
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_ACCOUNT_SID != "your_account_sid":
        return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    return None

@router.post("/call/initiate/{candidate_id}")
async def initiate_call(candidate_id: str, phone_number: str):
    """Initiate an outbound call to a candidate."""
    client = get_twilio_client()
    if not client:
        return {"error": "Twilio not properly configured in .env"}
    try:
        TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
        BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
        call = client.calls.create(
            to=phone_number,
            from_=TWILIO_PHONE_NUMBER,
            url=f"{BASE_URL}/twilio/voice/{candidate_id}?ngrok-skip-browser-warning=true",
            status_callback=f"{BASE_URL}/twilio/status/{candidate_id}",
            status_callback_event=['completed'],
            status_callback_method='POST'
        )
        await update_candidate(candidate_id, {
            "call_status": "in-progress",
            "last_call_timestamp": datetime.utcnow()
        })
        return {"message": "Call initiated", "call_sid": call.sid}
    except Exception as e:
        return {"error": str(e)}

COMMON_RESPONSES = {
    "GREETING": "Hello, this is the AI recruitment assistant calling regarding your job application.",
    "CHECK_AVAILABILITY": "Are you available right now for a short screening interview?",
    "ASK_DOMAIN": "Which domain did you apply for? For example Python, Data Science, Web Development.",
    "ASK_EXPERIENCE": "How many years of experience do you have?",
    "SCHEDULE": "Great. Your interview has been scheduled. Our HR team will contact you.",
    "REJECT": "Thank you for your time. Unfortunately you did not meet our current screening criteria.",
    "ERROR": "I'm sorry, there was a technical issue. Our HR team will contact you shortly.",
}

async def get_audio_response(response: VoiceResponse, text: str):
    """Helper to add Play or Say to TwiML."""
    audio_path = await generate_speech(text)
    BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
    if audio_path:
        audio_url = f"{BASE_URL}{audio_path}?ngrok-skip-browser-warning=true"
        response.play(audio_url)
    else:
        response.say(text)

@router.post("/twilio/voice/{candidate_id}")
async def twilio_voice(candidate_id: str):
    """Initial greeting and start of Gather."""
    response = VoiceResponse()
    try:
        await update_candidate(candidate_id, {
            "conversation_state": "GREETING",
            "call_start": datetime.utcnow(),
            "tech_questions_asked": 0,
            "tech_questions_correct": 0,
            "call_transcript": [] # Clear old transcript
        })
        
        greeting = COMMON_RESPONSES["GREETING"]
        await get_audio_response(response, greeting)
        await append_to_transcript(candidate_id, "ai", greeting)
        
        await update_candidate(candidate_id, {"conversation_state": "CHECK_AVAILABILITY"})
        availability_q = COMMON_RESPONSES["CHECK_AVAILABILITY"]
        
        gather = Gather(
            input="speech", 
            action=f"/twilio/process/{candidate_id}", 
            method="POST", 
            speechTimeout="2"
        )
        await get_audio_response(gather, availability_q)
        response.append(gather)
        await append_to_transcript(candidate_id, "ai", availability_q)
        
    except Exception as e:
        print(f"ERROR in twilio_voice: {e}")
        await get_audio_response(response, COMMON_RESPONSES["ERROR"])
        response.hangup()
        
    return Response(content=str(response), media_type="application/xml")

@router.post("/twilio/process/{candidate_id}")
async def twilio_process(candidate_id: str, request: Request):
    """Main state machine handler using RAG pipeline."""
    start_time = time.time()
    response = VoiceResponse()
    
    try:
        form_data = await request.form()
        raw_speech = form_data.get('SpeechResult', '')
        speech_result = clean_speech_result(raw_speech)
        
        candidate = await get_candidate(candidate_id)
        if not candidate:
            response.say("Candidate not found.")
            response.hangup()
            return Response(content=str(response), media_type="application/xml")
            
        state = candidate.get("conversation_state", "GREETING")
        domain = candidate.get("last_domain", "Python")
        
        # Log candidate speech
        if speech_result:
            await append_to_transcript(candidate_id, "candidate", speech_result)

        next_state = state
        ai_msg = ""
        should_gather = True
        update_data = {}

        if state == "CHECK_AVAILABILITY":
            affirmative_words = ["yes", "yeah", "sure", "ok", "available", "can", "speaking"]
            if not speech_result:
                ai_msg = "I'm sorry, I didn't hear you. Are you available for a short interview?"
                next_state = "CHECK_AVAILABILITY"
            elif any(word in speech_result.lower() for word in affirmative_words):
                next_state = "ASK_DOMAIN"
                ai_msg = COMMON_RESPONSES["ASK_DOMAIN"]
            else:
                ai_msg = "Thank you. We will contact you later. Goodbye."
                next_state = "END"
                should_gather = False
                update_data["call_status"] = "completed"

        elif state == "ASK_DOMAIN":
            # Simple domain detection
            detected_domain = "unknown"
            low_speech = speech_result.lower()
            if "python" in low_speech: detected_domain = "Python"
            elif "data" in low_speech or "science" in low_speech: detected_domain = "Machine Learning"
            elif "web" in low_speech or "dev" in low_speech: detected_domain = "Web Development"
            
            if detected_domain != "unknown":
                update_data["last_domain"] = detected_domain
                update_data["extracted_info.domain"] = detected_domain
                next_state = "ASK_EXPERIENCE"
                ai_msg = COMMON_RESPONSES["ASK_EXPERIENCE"]
            else:
                ai_msg = "I'm sorry, I didn't catch that. Which domain did you apply for? Python, Machine Learning, or Web Development?"
                next_state = "ASK_DOMAIN"

        elif state == "ASK_EXPERIENCE":
            years = "".join(filter(str.isdigit, speech_result))
            update_data["extracted_info.experience"] = years if years else "0"
            
            # Start RAG-based questions
            # We skip the first "EVALUATE" because there's no technical answer yet
            next_state = "ASK_QUESTION"
            update_data["tech_questions_asked"] = 0
            
            # Retrieve initial question for the domain from knowledge base (RAG)
            rag_result = await get_next_interview_turn("Start the interview", domain, [])
            ai_msg = rag_result["next_question"]

        elif state == "ASK_QUESTION":
            asked = candidate.get("tech_questions_asked", 0)
            correct = candidate.get("tech_questions_correct", 0)
            previous_questions = [msg["message"] for msg in candidate.get("call_transcript", []) if msg["role"] == "ai"]
            
            # Evaluate last answer using RAG
            rag_result = await get_next_interview_turn(speech_result, domain, previous_questions)
            
            update_data["tech_questions_asked"] = asked + 1
            if rag_result["score"] > 0:
                update_data["tech_questions_correct"] = correct + rag_result["score"]
            
            if asked + 1 >= 3: # Ask 3 questions
                # Final evaluation - LIBERAL: Require 2.0 out of 3.0 points to pass
                # Since correct=1.0 and partial=0.7, 2 correct (2.0) or 3 partial (2.1) pass.
                total_correct = correct + rag_result["score"]
                if total_correct >= 2.0:
                    ai_msg = "Excellent. You've passed our initial screening. " + COMMON_RESPONSES["SCHEDULE"]
                    next_state = "SCHEDULE"
                    update_data["screening_result"] = "passed"
                else:
                    ai_msg = COMMON_RESPONSES["REJECT"]
                    next_state = "REJECT"
                    update_data["screening_result"] = "failed"
            else:
                ai_msg = rag_result["next_question"]
                next_state = "ASK_QUESTION"

        elif state in ["SCHEDULE", "REJECT"]:
            ai_msg = "Goodbye and have a great day."
            next_state = "END"
            should_gather = False
            update_data["call_status"] = "completed"
            await generate_screening_report(candidate_id)

        # Apply updates
        update_data["conversation_state"] = next_state
        await update_candidate(candidate_id, update_data)
        
        # Log AI msg
        if ai_msg:
            await append_to_transcript(candidate_id, "ai", ai_msg)

        if should_gather:
            gather = Gather(input="speech", action=f"/twilio/process/{candidate_id}", method="POST", speechTimeout="2")
            await get_audio_response(gather, ai_msg)
            response.append(gather)
        else:
            await get_audio_response(response, ai_msg)
            response.hangup()

    except Exception as e:
        print(f"ERROR in twilio_process: {e}")
        traceback.print_exc()
        await get_audio_response(response, COMMON_RESPONSES["ERROR"])
        response.hangup()

    return Response(content=str(response), media_type="application/xml")

@router.post("/twilio/status/{candidate_id}")
async def twilio_status(candidate_id: str, request: Request):
    form_data = await request.form()
    duration = form_data.get("CallDuration", 0)
    await update_candidate(candidate_id, {
        "call_end": datetime.utcnow(),
        "call_duration_seconds": int(duration)
    })
    return {"status": "success"}
