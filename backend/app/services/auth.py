from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from bson import ObjectId
import os
from dotenv import load_dotenv
from ..db.database import get_db

load_dotenv()

# Password hashing configuration
pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated="bcrypt",  # mark bcrypt as deprecated to ensure new hashes use argon2
    argon2__time_cost=2,  # number of iterations
    argon2__memory_cost=102400,  # memory usage in kibibytes (100 MB)
    argon2__parallelism=8  # number of parallel threads
)

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> tuple[bool, Optional[str]]:
    """
    Verify a password against a hash and check if rehashing is needed.
    Returns a tuple of (is_valid: bool, new_hash: Optional[str])
    """
    try:
        is_valid = pwd_context.verify(plain_password, hashed_password)
        # Check if the hash needs to be updated (e.g., still using bcrypt)
        if is_valid and pwd_context.needs_update(hashed_password):
            new_hash = pwd_context.hash(plain_password)
            return True, new_hash
        return is_valid, None
    except Exception as e:
        print(f"[auth] password verify error: {e}")
        return False, None

def get_password_hash(password: str) -> str:
    """Generate a new password hash using the current preferred scheme (Argon2)"""
    return pwd_context.hash(password)

async def update_password_hash(db, user_id: str, new_hash: str) -> None:
    """Update a user's password hash in the database"""
    try:
        await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"password": new_hash}}
        )
        print(f"[auth] Successfully updated password hash to Argon2 for user {user_id}")
    except Exception as e:
        print(f"[auth] Failed to update password hash for user {user_id}: {e}")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db=Depends(get_db)
) -> dict:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise credentials_exception
    return user