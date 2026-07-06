import os
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "RAG Chatbot API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str = "a24224223"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    MONGODB_URI: str = "mongodb://localhost:27017/rag_chatbot"
    REDIS_URI: str = "redis://localhost:6379"
    
    # Vector Store
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    
    # LLM & Embeddings
    HUGGINGFACE_API_TOKEN: str = os.getenv("HUGGINGFACE_API_TOKEN")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL")
    LLM_MODEL: str = os.getenv("LLM_MODEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"

@lru_cache()
def get_settings():
    return Settings()
