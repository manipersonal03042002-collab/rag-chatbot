from sentence_transformers import SentenceTransformer
from app.core.config import get_settings
from app.db.chroma import get_chroma_collection
import uuid

settings = get_settings()

class RAGService:
    _embedder = None
    
    @classmethod
    def _get_embedder(cls):
        """Lazy load the embedding model only when needed"""
        if cls._embedder is None:
            try:
                cls._embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
                print(f"✅ Loaded embedding model: {settings.EMBEDDING_MODEL}")
            except Exception as e:
                print(f"⚠️  Embedding model loading failed: {e}. Using mock embeddings.")
                cls._embedder = "mock"
        return cls._embedder
    
    @classmethod
    async def retrieve(cls, query: str, top_k: int = 3):
        """Retrieve relevant documents for a query"""
        try:
            embedder = cls._get_embedder()
            
            if embedder == "mock":
                # Return empty results if model unavailable
                return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
            
            # Generate query embedding
            query_embedding = embedder.encode(query).tolist()
            
            # Query ChromaDB
            collection = get_chroma_collection()
            
            # Debug: Check collection size
            collection_count = collection.count()
            print(f"📊 ChromaDB collection contains {collection_count} documents")
            
            if collection_count == 0:
                print("⚠️  No documents in collection! Please upload documents first.")
                return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
            
            # Query with proper limiting
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, collection_count)
            )
            
            # Filter by similarity threshold (only keep relevant results)
            # Lower distance = more similar
            SIMILARITY_THRESHOLD = 2.5  # Relaxed threshold for better recall
            
            filtered_docs = []
            filtered_metadatas = []
            filtered_distances = []
            
            if results.get('distances') and len(results['distances']) > 0:
                for idx, distance in enumerate(results['distances'][0]):
                    if distance < SIMILARITY_THRESHOLD:
                        if results.get('documents') and len(results['documents']) > 0:
                            filtered_docs.append(results['documents'][0][idx])
                        if results.get('metadatas') and len(results['metadatas']) > 0:
                            filtered_metadatas.append(results['metadatas'][0][idx])
                        filtered_distances.append(distance)
            
            docs_found = len(filtered_docs)
            print(f"📚 Retrieved {docs_found} relevant documents for query: '{query[:50]}...'")
            if docs_found > 0:
                print(f"   Best match distance: {filtered_distances[0]:.3f}")
            
            return {
                "documents": [filtered_docs],
                "metadatas": [filtered_metadatas],
                "distances": [filtered_distances]
            }
            
        except Exception as e:
            print(f"⚠️  Retrieval error: {e}")
            import traceback
            traceback.print_exc()
            # Return empty results on error
            return {"documents": [[]], "metadatas": [[]], "distances": [[]]}

    @classmethod
    async def add_document(cls, text: str, metadata: dict):
        """Add a document to the vector store"""
        try:
            embedder = cls._get_embedder()
            if embedder == "mock":
                print("⚠️  Cannot index document: Embedding model unavailable")
                return False
            
            # Generate embedding
            embedding = embedder.encode(text).tolist()
            
            # Add to ChromaDB
            collection = get_chroma_collection()
            collection.add(
                documents=[text],
                metadatas=[metadata],
                embeddings=[embedding],
                ids=[str(metadata.get("id", uuid.uuid4()))]
            )
            print(f"✅ Indexed document: {metadata.get('filename', 'unknown')}")
            return True
            
        except Exception as e:
            print(f"❌ Indexing error: {e}")
            raise e

