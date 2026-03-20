import sys
import os
import asyncio

# Add current dir to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.document_loader import load_document
from rag.text_chunker import get_chunks
from rag.embeddings import get_embedding
from rag.pinecone_client import get_index, upsert_chunks

# Sample data for initial testing
SAMPLE_DATA = [
    {
        "domain": "Python",
        "content": """
Python is a high-level, interpreted programming language. 
Key concepts include:
- Decorators: A way to modify functions without changing their source code.
- Generators: Functions that return an iterator and yield values one by one.
- List Comprehensions: A concise way to create lists.
- PEP 8: The style guide for Python code.
- Global Interpreter Lock (GIL): A mutex that protects access to Python objects, preventing multiple threads from executing Python bytecodes at once.
"""
    },
    {
        "domain": "Machine Learning",
        "content": """
Machine Learning (ML) is a field of AI that focuses on building systems that learn from data.
Common concepts:
- Supervised Learning: Learning from labeled data (e.g., Regression, Classification).
- Unsupervised Learning: Learning from unlabeled data (e.g., Clustering, PCA).
- Overfitting: When a model learns noise in the training data instead of the underlying pattern.
- Feature Engineering: Creating new features from raw data to improve model performance.
- Cross-Validation: A technique to assess how a model will generalize to an independent data set.
"""
    }
]

async def ingest_sample_data():
    """Ingest sample interview knowledge into Pinecone."""
    print("Initializing Pinecone Index...")
    index = get_index()
    
    for item in SAMPLE_DATA:
        domain = item["domain"]
        print(f"Processing domain: {domain}...")
        
        chunks = get_chunks(item["content"], chunk_size=200, overlap=50)
        embeddings = [get_embedding(c) for c in chunks]
        metadata_list = [{"domain": domain, "source": "sample_data"} for _ in chunks]
        
        print(f"Upserting {len(chunks)} chunks for {domain}...")
        upsert_chunks(index, chunks, embeddings, metadata_list)
        
    print("Ingestion complete!")

if __name__ == "__main__":
    asyncio.run(ingest_sample_data())
