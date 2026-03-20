import os
from rag.pinecone_client import get_index, domain_exists
from dotenv import load_dotenv

load_dotenv("../.env")

def test_check():
    index = get_index()
    print(f"Checking for 'Python'...")
    exists = domain_exists(index, "Python")
    print(f"Exists: {exists}")
    
    # Try querying directly to see what's in there
    results = index.query(
        vector=[0.0] * 768,
        top_k=5,
        include_metadata=True
    )
    print("\nRecent metadata in index:")
    for match in results.get("matches", []):
        print(f"- ID: {match['id']}, Metadata: {match.get('metadata')}")

if __name__ == "__main__":
    test_check()
