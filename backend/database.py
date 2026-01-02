import certifi
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import PyMongoError

from utils.settings import get_settings

mongo_client: AsyncIOMotorClient | None = None

def get_database():
    if mongo_client is None:
        raise RuntimeError("Mongo client is not initialized")
    settings = get_settings()
    return mongo_client[settings.mongo_db_name]


def connect_to_mongo() -> None:
    global mongo_client
    if mongo_client:
        return
    settings = get_settings()
    
    try:
        # Check if it's a local MongoDB (without srv or requiring TLS)
        is_local = "localhost" in settings.mongo_uri or "127.0.0.1" in settings.mongo_uri or "mongodb://" in settings.mongo_uri
        
        if is_local:
            # Local MongoDB connection (no TLS)
            mongo_client = AsyncIOMotorClient(
                settings.mongo_uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000
            )
            print(f"MongoDB connection initialized (local): {settings.mongo_uri}")
        else:
            # MongoDB Atlas or cloud connection (with TLS)
            mongo_client = AsyncIOMotorClient(
                settings.mongo_uri,
                tls=True,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000
            )
            print(f"MongoDB connection initialized with TLS: {certifi.where()}")
    except Exception as e:
        print(f"Failed to initialize MongoDB connection: {e}")
        raise


def close_mongo_connection() -> None:
    global mongo_client
    if mongo_client:
        try:
            mongo_client.close()
        except PyMongoError:
            pass
        finally:
            mongo_client = None
