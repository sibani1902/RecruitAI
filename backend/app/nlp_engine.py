import os
import requests
from typing import Dict, Any, List

RASA_SERVER_URL = os.getenv("RASA_SERVER_URL", "http://localhost:5005")

async def get_rasa_response(sender_id: str, message: str) -> List[Dict[str, Any]]:
    """
    Send a message to the Rasa server and get the bot's response.
    Returns a list of dictionaries, usually containing 'text' and 'recipient_id'.
    """
    url = f"{RASA_SERVER_URL}/webhooks/rest/webhook"
    
    payload = {
        "sender": sender_id,  # Usually candidate_id or call_sid
        "message": message
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        # Rasa returns a list of bot responses
        return response.json()
    except Exception as e:
        print(f"Error connecting to Rasa NLP engine: {e}")
        # Return a fallback response
        return [{"recipient_id": sender_id, "text": "I'm having trouble understanding right now. Let's try again."}]

async def extract_tracker_status(sender_id: str) -> Dict[str, Any]:
    """
    Get the current conversation state, including extracted slots/entities from Rasa tracker.
    Returns dictionary with slot values.
    """
    url = f"{RASA_SERVER_URL}/conversations/{sender_id}/tracker"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        tracker_data = response.json()
        
        # Extract slots
        slots = tracker_data.get("slots", {})
        
        return {
            "years_of_experience": slots.get("years_of_experience"),
            "extracted_skills": slots.get("extracted_skills"),
            "interview_time": slots.get("interview_time")
        }
    except Exception as e:
        print(f"Error fetching tracker data from Rasa: {e}")
        return {}
