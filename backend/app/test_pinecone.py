import os
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv("../.env")

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = os.getenv("PINECONE_INDEX_NAME", "recruitment-knowledge-base")

def test():
    print(f"Index name: {index_name}")
    try:
        indexes = pc.list_indexes()
        print(f"Available indexes: {[idx.name for idx in indexes]}")
        
        index = pc.Index(index_name)
        print("Fetching index stats...")
        stats = index.describe_index_stats()
        print(f"Index stats: {stats}")
        
        # Try a simple query without filter first
        print("Querying for any vectors...")
        any_res = index.query(
            vector=[0.0]*768,
            top_k=5,
            include_metadata=True
        )
        print(f"Any vectors: {any_res}")
        
        # Try a simple query with filter
        print("\nQuerying for domain 'Python'...")
        res = index.query(
            vector=[0.0]*768,
            filter={"domain": "Python"},
            top_k=1
        )
        print(f"Results for Python: {res}")
        print(f"Match count: {len(res.get('matches', []))}")
    except Exception as e:
        print(f"Error during test: {e}")

if __name__ == "__main__":
    test()
