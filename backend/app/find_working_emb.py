import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv("../.env")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def test_config(model, task_type=None):
    print(f"Testing: {model} | TaskType: {task_type}")
    try:
        if task_type:
            res = genai.embed_content(model=model, content="test content", task_type=task_type)
        else:
            res = genai.embed_content(model=model, content="test content")
        print(f"  ✅ SUCCESS! Length: {len(res['embedding'])}")
        return True
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
        return False

# Models to try
models_to_try = [
    "models/text-embedding-004",
    "models/embedding-001",
    "models/gemini-embedding-001"
]

task_types = [None, "retrieval_document", "retrieval_query", "document"]

successes = []
for m in models_to_try:
    for t in task_types:
        if test_config(m, t):
            successes.append((m, t))

print("\n--- Summary of Working Configurations ---")
for s in successes:
    print(f"Model: {s[0]}, TaskType: {s[1]}")

if not successes:
    print("\nListing ALL available models as fallback:")
    for m in genai.list_models():
        if 'embedContent' in m.supported_generation_methods:
            print(f"Potential: {m.name}")
