import os
import httpx

RASA_SERVER_URL = os.getenv("RASA_SERVER_URL", "http://localhost:5005")

async def send_message_to_rasa(candidate_id: str, message: str) -> tuple[str, dict]:
    """
    Sends a message to the Rasa REST channel and returns a tuple:
    (concatenated bot response, extracted slots dict).
    """
    # Rasa's default REST webhook endpoint
    url = f"{RASA_SERVER_URL}/webhooks/rest/webhook"
    tracker_url = f"{RASA_SERVER_URL}/conversations/{candidate_id}/tracker"
    
    payload = {
        "sender": candidate_id,
        "message": message
    }
    
    bot_text = "I didn't quite catch that."
    slots = {}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=10.0)
            
            if response.status_code == 200:
                rasa_responses = response.json()
                text = " ".join([resp.get("text", "") for resp in rasa_responses if "text" in resp])
                if text:
                    bot_text = text
            else:
                print(f"Rasa server error: {response.status_code} - {response.text}")
                bot_text = "I'm having trouble connecting to my brain right now."

            # Fetch tracker to get slots
            tracker_response = await client.get(tracker_url, timeout=10.0)
            if tracker_response.status_code == 200:
                tracker_data = tracker_response.json()
                slots = tracker_data.get("slots", {})
                
            return bot_text, slots
            
    except Exception as e:
        print(f"Failed to communicate with Rasa: {str(e)}")
        return "Sorry, I am experiencing temporary technical difficulties.", slots
