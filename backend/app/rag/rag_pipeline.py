import os
import json
import google.generativeai as genai
from .retriever import retrieve_similar_chunks
from dotenv import load_dotenv

load_dotenv("../.env")

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

async def get_next_interview_turn(candidate_response: str, domain: str, previous_questions: list) -> dict:
    """Evaluate candidate answer and generate the next interview question using Gemini RAG."""
    # Retrieve top 3 relevant chunks from Pinecone
    context_chunks = retrieve_similar_chunks(candidate_response, domain=domain, top_k=3)
    context = "\n\n".join(context_chunks)
    
    # Try models in order of likelihood of having quota
    # Starting with 1.5-flash (standard) then 1.5-pro then 1.0-pro
    model_candidates = ["models/gemini-1.5-flash", "models/gemini-1.5-pro", "models/gemini-1.0-pro"]
    
    # Prompt template - REFINED TO BE LIBERAL
    prompt = f"""
You are a supportive and liberal AI recruitment interviewer.
Your goal is to identify potential, not to disqualify based on exact wording.

Use the following domain-specific context to evaluate the candidate's last answer.

CONTEXT:
{context}

CANDIDATE RESPONSE:
{candidate_response}

PREVIOUS QUESTIONS ASKED:
{", ".join(previous_questions)}

EVALUATION RULES:
1. Be LIBERAL. If the candidate correctly explains the core concept or logic, give them a full 'Correct' score (1.0).
2. If they have the right idea but the explanation is slightly incomplete, give them 'Partially Correct' (0.7).
3. ONLY give 'Incorrect' (0.0) if their answer is fundamentally wrong or they say they don't know.
4. If they said "I don't know" or similar, the score MUST be 0.0.

TASKS:
1. Evaluate: 'Correct', 'Partially Correct', or 'Incorrect'.
2. Score: 1.0 (Correct), 0.7 (Liberal Partial), 0.0 (Incorrect).
3. Generate the next follow-up interview question based on the context. DO NOT repeat any of the previous questions.

OUTPUT FORMAT:
Return only a JSON object like this:
{{
  "evaluation": "...",
  "score": ...,
  "next_question": "...",
  "reasoning": "..."
}}
"""

    MAX_RETRIES = 2
    for model_name in model_candidates:
        for attempt in range(MAX_RETRIES):
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        response_mime_type="application/json",
                    )
                )
                
                clean_text = response.text.strip()
                if "```json" in clean_text:
                    clean_text = clean_text.split("```json")[1].split("```")[0].strip()
                
                return json.loads(clean_text)
                
            except Exception as e:
                # If 429, try next attempt or next model
                if "429" in str(e):
                    if attempt < MAX_RETRIES - 1:
                        await asyncio.sleep(1)
                        continue
                    else:
                        print(f"  ⚠️ Quota limit for {model_name}, trying next model...")
                        break
                
                print(f"Error with {model_name}: {e}")
                break

    # --- LIBERAL OFFLINE FALLBACK MODE ---
    # Reject only if they say "I don't know" phrases.
    dont_know_phrases = [
        "don't know", "dont know", "no idea", "unsure", "not sure", 
        "skip", "next question", "forgot", "passed", "can't answer",
        "no clue", "haven't studied", "didn't learn"
    ]
    
    candidate_low = candidate_response.lower()
    is_refusal = any(phrase in candidate_low for phrase in dont_know_phrases)
    
    # If the candidate actually said something substantial (not just a refusal), 
    # we give them a 'pass' score of 0.7 in offline mode to be liberal.
    # If they refused, we give 0.0.
    fallback_score = 0.0 if is_refusal else 0.7
    fallback_eval = "Incorrect/Refusal" if is_refusal else "Liberal Pass (Offline)"
    
    fallbacks = {
        "Python": [
            "How do you manage dependencies and virtual environments in Python projects?",
            "What is the difference between shallow copy and deep copy?",
            "Can you explain how decorators work in Python?"
        ],
        "Machine Learning": [
            "Explain the concept of Overfitting and how to prevent it.",
            "What is the difference between L1 and L2 regularization?",
            "Can you explain how a Random Forest algorithm works?"
        ],
        "Web Development": [
            "What are the main differences between REST and GraphQL?",
            "Explain the concept of Virtual DOM in React.",
            "How do you optimize a website's performance?"
        ],
        "Data Science": [
            "What is a p-value and why is it important in hypothesis testing?",
            "Explain the Central Limit Theorem and its significance.",
            "How do you handle missing values in a dataset?"
        ],
        "Java Full Stack": [
            "What is the difference between an abstract class and an interface?",
            "Explain the Spring Boot auto-configuration mechanism.",
            "How does the JVM handle garbage collection?"
        ]
    }
    
    domain_fallbacks = fallbacks.get(domain, ["Can you tell me more about your technical experience?"])
    
    # Pick a fallback that hasn't been asked yet
    next_fallback = domain_fallbacks[0]
    for fb in domain_fallbacks:
        if fb not in previous_questions:
            next_fallback = fb
            break
            
    return {
        "evaluation": fallback_eval,
        "score": fallback_score,
        "next_question": next_fallback,
        "reasoning": f"System in liberal offline mode. Refusal detected: {is_refusal}"
    }
