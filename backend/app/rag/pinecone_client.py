import os
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv("../.env")

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = os.getenv("PINECONE_INDEX_NAME", "recruitment-knowledge-base")

def get_index():
    """Get or create the Pinecone index."""
    if index_name not in pc.list_indexes().names():
        pc.create_index(
            name=index_name,
            dimension=768, # Gemini Embedding dimension
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
    return pc.Index(index_name)

def upsert_chunks(index, chunks, embeddings, metadata_list):
    """Upsert vectors into Pinecone."""
    vectors = []
    for i, (chunk, emb, meta) in enumerate(zip(chunks, embeddings, metadata_list)):
        vectors.append({
            "id": f"chunk_{i}_{hash(chunk)}",
            "values": emb,
            "metadata": {**meta, "text": chunk}
        })
    index.upsert(vectors=vectors)

def domain_exists(index, domain: str) -> bool:
    """Check if vectors for a specific domain already exist."""
    results = index.query(
        vector=[0.0] * 768, # Dummy vector for metadata filtering
        filter={"domain": domain},
        top_k=1,
        include_metadata=False
    )
    return len(results.get("matches", [])) > 0
