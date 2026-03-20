import os
from .pinecone_client import pc, index_name
from .embeddings import get_embedding

def retrieve_similar_chunks(query: str, domain: str = None, top_k: int = 3) -> list:
    """Retrieve top_k chunks from Pinecone based on semantic similarity."""
    index = pc.Index(index_name)
    query_emb = get_embedding(query)
    
    filter = None
    if domain:
        filter = {"domain": {"$eq": domain}}
        
    results = index.query(
        vector=query_emb,
        top_k=top_k,
        include_metadata=True,
        filter=filter
    )
    
    return [match.metadata['text'] for match in results.matches]
