from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from bson import ObjectId
from ..models.user import UserCreate, User
from ..services.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    update_password_hash
)
from ..db.database import get_db

router = APIRouter()

@router.post("/register", response_model=User)
async def register(user: UserCreate, db=Depends(get_db)):
    # Check if user already exists
    if await db.users.find_one({"email": user.email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user_dict = user.dict()
    # Truncate password to 72 characters for bcrypt
    user_dict["hashed_password"] = get_password_hash(user_dict.pop("password")[:72])
    user_dict["_id"] = ObjectId()
    
    await db.users.insert_one(user_dict)
    
    # Always return a valid datetime for created_at
    created_at = user_dict.get("created_at")
    if created_at is None:
        from datetime import datetime
        created_at = datetime.utcnow()
    return {
        "id": str(user_dict["_id"]),
        "email": user.email,
        "username": user.username,
        "created_at": created_at
    }

@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db)
):
    # Find user
    user = await db.users.find_one({"email": form_data.username})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password and check if rehashing is needed
    is_valid, new_hash = verify_password(form_data.password, user["hashed_password"])
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # If a new hash was generated (password was in old bcrypt format), update it
    if new_hash:
        await update_password_hash(db, str(user["_id"]), new_hash)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user["_id"])},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }