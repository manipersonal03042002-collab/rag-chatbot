from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.db import mongo, redis
from app.api import auth, chat, admin, documents

settings = get_settings()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint (no dependencies)
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "RAG Chatbot API"}

# Startup event
@app.on_event("startup")
async def startup_event():
    print("🚀 Starting RAG Chatbot API...")
    print(f"📍 Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")
    
    # Try to connect to databases (but don't fail if they're unavailable)
    try:
        await mongo.connect_mongo()
    except Exception as e:
        print(f"⚠️  MongoDB connection failed: {e}. Continuing without MongoDB.")
    
    try:
        await redis.connect_redis()
    except Exception as e:
        print(f"⚠️  Redis connection failed: {e}. Continuing without Redis.")
    
    print("✅ Server started successfully!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    print("👋 Shutting down RAG Chatbot API...")
    await mongo.close_mongo()
    await redis.close_redis()

# Include routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
app.include_router(chat.router, prefix=f"{settings.API_V1_STR}/chat", tags=["Chat"])
app.include_router(documents.router, prefix=f"{settings.API_V1_STR}/documents", tags=["Documents"])
app.include_router(admin.router, prefix=f"{settings.API_V1_STR}/admin", tags=["Admin"])

@app.get("/")
async def root():
    return {
        "message": "RAG Chatbot API",
        "version": settings.VERSION,
        "docs": "/docs"
    }
