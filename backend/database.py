from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

# Defaults
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "local_event_recommender")

async def init_db(document_models: List):
    try:
        client = AsyncIOMotorClient(MONGODB_URI)
        # Verify connection immediately
        await client.server_info()
        await init_beanie(database=client[DATABASE_NAME], document_models=document_models)
        print(f"Connected to MongoDB")
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to connect to MongoDB: {e}")
        # Re-raise to let the caller handle it or crash if necessary, but now we have clearer logs
        raise e
