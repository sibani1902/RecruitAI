import tiktoken

def get_chunks(text: str, chunk_size: int = 500, overlap: int = 100) -> list:
    """Split text into chunks of specified token count with overlap."""
    encoding = tiktoken.get_encoding("cl100k_base") # Optimized for GPT models
    tokens = encoding.encode(text)
    
    chunks = []
    for i in range(0, len(tokens), chunk_size - overlap):
        chunk_tokens = tokens[i : i + chunk_size]
        chunks.append(encoding.decode(chunk_tokens))
        if i + chunk_size >= len(tokens):
            break
            
    return chunks
