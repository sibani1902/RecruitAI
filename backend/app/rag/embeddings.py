import os
import time
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv("../.env")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Use gemini-embedding-001 as the robust default
DEFAULT_EMBED_MODEL = "models/gemini-embedding-001"

def get_embedding(text: str, model: str = DEFAULT_EMBED_MODEL, retries: int = 5) -> list:
    """
    Generate embeddings using Gemini API with robust retries and error handling.
    Returns a 768-dimensional vector.
    """
    if not text or not text.strip():
        # Pinecone fails on zero vectors, return tiny noise
        return [0.00001] * 768
        
    for attempt in range(retries):
        try:
            # First attempt: Try with retrieval_document task type (standard for RAG)
            try:
                result = genai.embed_content(
                    model=model,
                    content=text,
                    task_type="retrieval_document",
                    output_dimensionality=768
                )
                return result['embedding']
            except Exception as e:
                # If specifically a 429 (Rate Limit), raise to the retry handler
                if "429" in str(e):
                    raise e
                # Otherwise, try a simpler call without task_type
                result = genai.embed_content(
                    model=model,
                    content=text,
                    output_dimensionality=768
                )
                return result['embedding']
                
        except Exception as e:
            if "429" in str(e) and attempt < retries - 1:
                # Exponential backoff: 30s, 60s, 120s...
                wait_time = (2 ** attempt) * 30
                print(f"  ⏳ Gemini Rate Limit (429). Retrying in {wait_time}s... (Attempt {attempt+1}/{retries})")
                time.sleep(wait_time)
            elif "404" in str(e):
                print(f"  ❌ Model {model} not found. Ensure API key has access.")
                break
            else:
                print(f"  ❌ Embedding Error for '{text[:30]}...': {e}")
                break
                
    # Fallback: Return tiny noise vector to prevent breaking bulk upserts
    return [0.00001] * 768
