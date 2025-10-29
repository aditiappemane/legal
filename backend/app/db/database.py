from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Request
import os
from dotenv import load_dotenv

load_dotenv()

async def get_database():
    client = AsyncIOMotorClient(os.getenv("MONGODB_URL"))
    return client[os.getenv("DB_NAME")]

# Database dependency
async def get_db(request: Request):
    """
    Dependency that returns the database instance
    """
    return request.app.database