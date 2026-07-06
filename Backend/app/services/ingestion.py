import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.db.chroma import get_chroma_collection
from sentence_transformers import SentenceTransformer

# Initialize embedding model (lazy load might be better)
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

class IngestionService:
    @staticmethod
    async def process_file(file_path: str, file_type: str):
        # 1. Load Document
        if file_type == "pdf":
            loader = PyPDFLoader(file_path)
        elif file_type == "docx":
            loader = Docx2txtLoader(file_path)
        elif file_type == "txt":
            loader = TextLoader(file_path)
        else:
            raise ValueError("Unsupported file type")
            
        documents = loader.load()
        
        # 2. Split Text
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_documents(documents)
        
        # 3. Generate Embeddings & Store in Chroma
        collection = get_chroma_collection()
        
        ids = [f"{os.path.basename(file_path)}_{i}" for i in range(len(chunks))]
        texts = [chunk.page_content for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]
        
        embeddings = embedding_model.encode(texts).tolist()
        
        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )
        
        return len(chunks)
