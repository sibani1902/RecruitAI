import sys
import os
import asyncio
from pathlib import Path

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.text_chunker import get_chunks
from rag.embeddings import get_embedding
from rag.pinecone_client import get_index, upsert_chunks
from dotenv import load_dotenv

load_dotenv("../.env")

KNOWLEDGE_DIR = Path("knowledge_base")

async def ingest_file(file_path: Path, index):
    """Chunk and ingest a single text file."""
    domain = file_path.stem.replace("_", " ").title()
    print(f"📄 Processing domain: {domain}...")
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    chunks = get_chunks(content, chunk_size=500, overlap=100)
    print(f"  ✂️ Split into {len(chunks)} chunks.")
    
    embeddings = []
    valid_chunks = []
    
    for i, chunk in enumerate(chunks):
        print(f"  ✨ Embedding chunk {i+1}/{len(chunks)}...", end="\r")
        try:
            # embeddings.py has its own retry logic
            emb = get_embedding(chunk)
            embeddings.append(emb)
            valid_chunks.append(chunk)
            # Sleep to stay under RPM even if embedding quota is large
            await asyncio.sleep(2)
        except Exception as e:
            print(f"\n  ⚠️ Failed to embed chunk {i+1}: {e}")
            
    if embeddings:
        metadata_list = [{"domain": domain, "source": "local_kb"} for _ in valid_chunks]
        upsert_chunks(index, valid_chunks, embeddings, metadata_list)
        print(f"\n✅ Successfully ingested {domain}")
    else:
        print(f"\n❌ No embeddings generated for {domain}")

async def main():
    print("🚀 Starting Local Knowledge Base Ingestion...")
    index = get_index()
    
    files = list(KNOWLEDGE_DIR.glob("*.txt"))
    if not files:
        print(f"❌ No .txt files found in {KNOWLEDGE_DIR}")
        return
        
    for file in files:
        await ingest_file(file, index)
    
    print("\n🎉 Ingestion Complete!")

if __name__ == "__main__":
    asyncio.run(main())
