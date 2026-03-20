import sys
import os
import asyncio
from pathlib import Path

# Add current dir to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.document_loader import load_document
from rag.text_chunker import get_chunks
from rag.embeddings import get_embedding
from rag.pinecone_client import get_index, upsert_chunks

# Directory where user can drop their PDFs, TXTs, etc.
KNOWLEDGE_DIR = Path("knowledge_base")

async def ingest_file(file_path: Path, domain: str):
    """process a single file and upload to Pinecone."""
    print(f"📄 Processing {file_path.name} for {domain}...")
    try:
        text = load_document(str(file_path))
        chunks = get_chunks(text, chunk_size=500, overlap=100)
        
        embeddings = [get_embedding(c) for c in chunks]
        metadata_list = [{"domain": domain, "source": file_path.name} for _ in chunks]
        
        index = get_index()
        upsert_chunks(index, chunks, embeddings, metadata_list)
        print(f"✅ Successfully ingested {len(chunks)} chunks from {file_path.name}")
    except Exception as e:
        print(f"❌ Error processing {file_path.name}: {e}")

async def run_ingestion():
    """Scan knowledge_base directory and ingest files."""
    if not KNOWLEDGE_DIR.exists():
        os.makedirs(KNOWLEDGE_DIR)
        print(f"Created {KNOWLEDGE_DIR} directory. Please add your documents there.")
        return

    # To keep it simple, we assume subfolders define the domain
    # e.g. knowledge_base/Python/interview.pdf -> domain: Python
    has_files = False
    for domain_folder in KNOWLEDGE_DIR.iterdir():
        if domain_folder.is_dir():
            domain = domain_folder.name
            for file_path in domain_folder.glob("*"):
                if file_path.suffix.lower() in [".pdf", ".txt", ".docx", ".md"]:
                    await ingest_file(file_path, domain)
                    has_files = True
        elif domain_folder.is_file() and domain_folder.suffix.lower() in [".pdf", ".txt", ".docx", ".md"]:
            # Files in root go to 'General' or user can specify
            await ingest_file(domain_folder, "General")
            has_files = True

    if not has_files:
        print("No supported files found in knowledge_base/. Add some PDF, TXT, or DOCX files!")

if __name__ == "__main__":
    asyncio.run(run_ingestion())
