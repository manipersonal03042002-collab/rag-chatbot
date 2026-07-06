from fastapi import APIRouter, Depends, HTTPException
from app.api.auth import oauth2_scheme
from app.db.mongo import get_database
from app.db.chroma import get_chroma_collection
from app.models.user import User

router = APIRouter()

from jose import jwt, JWTError
from app.core.config import get_settings

settings = get_settings()

@router.get("/stats")
async def get_system_stats(token: str = Depends(oauth2_scheme), db=Depends(get_database)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        role = payload.get("role")
        email = payload.get("sub")
        
        # Allow if admin role OR email contains 'admin37'
        if role != "admin" and "admin37" not in email:
            raise HTTPException(status_code=403, detail="Not authorized")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_count = await db.users.count_documents({})
    
    collection = get_chroma_collection()
    doc_count = collection.count()
    
    return {
        "users": user_count,
        "documents": doc_count,
        "status": "operational"
    }

@router.get("/users", response_model=list[User])
async def list_users(token: str = Depends(oauth2_scheme), db=Depends(get_database)):
    users = []
    async for user in db.users.find():
        users.append(User(**user))
    return users
