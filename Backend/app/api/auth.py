from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.db.mongo import get_database
from app.utils.security import verify_password, get_password_hash, create_access_token
from app.models.user import UserCreate, User, UserInDB
from datetime import timedelta
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

@router.post("/signup", response_model=User)
async def signup(user: UserCreate, db=Depends(get_database)):
    try:
        existing_user = await db.users.find_one({"email": user.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        hashed_password = get_password_hash(user.password)
        user_data = user.dict(exclude={"password"})
        user_in_db = UserInDB(**user_data, hashed_password=hashed_password)
        
        new_user = await db.users.insert_one(user_in_db.dict())
        created_user = await db.users.find_one({"_id": new_user.inserted_id})
        
        # Convert ObjectId to string for Pydantic
        if created_user and "_id" in created_user:
            created_user["_id"] = str(created_user["_id"])
        
        return User(**created_user)
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Signup Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_database)):
    user = await db.users.find_one({"email": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"], "role": user.get("role", "user")}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}
