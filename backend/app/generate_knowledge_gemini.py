import sys
import os
import asyncio
import google.generativeai as genai
from pathlib import Path

# Add current dir to path for robust imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.text_chunker import get_chunks
from rag.embeddings import get_embedding
from rag.pinecone_client import get_index, upsert_chunks, domain_exists
from dotenv import load_dotenv

# Load Env
load_dotenv("../.env")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Configuration
DOMAINS = ["Python", "Machine Learning", "Web Development", "Java Full Stack", "Data Science"]
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

async def generate_domain_knowledge(domain: str, retries: int = 3) -> str:
    """
    Generates domain-specific interview knowledge using Gemini.
    Handles 429 Rate Limits with exponential backoff.
    """
    print(f"🤖 Generating knowledge for: {domain}...")
    
    # Use 'models/gemini-2.0-flash' which is verified to be available and has high free tier limits (1500 RPM)
    model_name = "models/gemini-2.0-flash"

    prompt = f"""
    Generate a comprehensive interview knowledge base for the domain: {domain}.
    Include:
    1. Core concepts and definitions.
    2. Common interview questions (Basic, Intermediate, Advanced).
    3. Technical terminology and detailed explanations.
    4. Evaluation criteria for a senior engineer role.
    
    Format accurately as a detailed text guide.
    """
    
    for attempt in range(retries):
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            if "429" in str(e) and attempt < retries - 1:
                wait_time = 60 * (attempt + 1)
                print(f"  ⏳ Generation rate limited. Waiting {wait_time}s...")
                await asyncio.sleep(wait_time)
            else:
                print(f"  ❌ Generation Error for {domain}: {e}")
                return ""
    return ""

async def run_ai_ingestion():
    """
    Main ingestion pipeline: Generate -> Chunk -> Embed -> Upsert.
    """
    print("🚀 Starting RAG Knowledge Ingestion...")
    try:
        index = get_index()
    except Exception as e:
        print(f"❌ Failed to connect to Pinecone: {e}")
        return

    for domain in DOMAINS:
        # Step 0: Check if domain already ingested
        if domain_exists(index, domain):
            print(f"⏩ Domain {domain} already exists in Pinecone. Skipping...")
            continue

        # Step 1: Generate Content
        content = await generate_domain_knowledge(domain)
        if not content:
            print(f"⚠️ Skipping {domain} due to generation failure.")
            continue
            
        print(f"📄 Processing {domain} content ({len(content)} chars)...")
        
        # Step 2: Chunk Text
        chunks = get_chunks(content, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
        
        # Step 3: Generate Embeddings with per-chunk retry logic
        embeddings = []
        valid_chunks = []
        
        for i, chunk in enumerate(chunks):
            print(f"  ✨ Embedding chunk {i+1}/{len(chunks)}...", end="\r")
            try:
                # get_embedding in rag.embeddings handles its own internal 429 retries
                emb = get_embedding(chunk)
                embeddings.append(emb)
                valid_chunks.append(chunk)
                
                # Small mandatory delay to stay under Free Tier 15 RPM for embeddings
                await asyncio.sleep(5) 
            except Exception as e:
                print(f"\n  ⚠️ Failed to embed chunk {i+1}, skipping: {e}")
                continue
                
        if not embeddings:
            print(f"\n❌ No valid embeddings generated for {domain}.")
            continue

        # Step 4: Upsert to Pinecone
        print(f"\n📤 Upserting {len(embeddings)} vectors to Pinecone...")
        metadata_list = [{"domain": domain, "source": "Gemini-AI-Generated"} for _ in valid_chunks]
        
        try:
            upsert_chunks(index, valid_chunks, embeddings, metadata_list)
            print(f"✅ Successfully ingested {domain}")
        except Exception as e:
            print(f"❌ Failed to upsert {domain} to Pinecone: {e}")
            
        # Cooldown between domains to avoid global quota exhausts
        print(f"  💤 Domain Cooldown (60s)...")
        await asyncio.sleep(60)

    print("\n🎉 RAG Ingestion Pipeline Complete!")

if __name__ == "__main__":
    asyncio.run(run_ai_ingestion())
