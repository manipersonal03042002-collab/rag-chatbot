import chromadb
from app.core.config import get_settings

settings = get_settings()

chroma_client = None

def get_chroma_client():
    global chroma_client
    if chroma_client is None:
        chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        print(f"Connected to ChromaDB at {settings.CHROMA_PERSIST_DIR}")
    return chroma_client

def get_chroma_collection():
    client = get_chroma_client()
    collection = client.get_or_create_collection(name="rag_documents")
    return collection
