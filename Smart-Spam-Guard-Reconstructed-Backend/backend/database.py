"""Optional MongoDB connection. The API still works without MongoDB."""
import os

user_inputs_collection = None
blockchain_collection = None
client = None

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

try:
    from pymongo import MongoClient
    import certifi

    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000,
        tlsCAFile=certifi.where() if MONGO_URI.startswith("mongodb+srv://") else None,
    )
    client.admin.command("ping")
    db = client["smart_spam_guard"]
    user_inputs_collection = db["user_inputs"]
    blockchain_collection = db["blockchain_blocks"]
    print("Connected to MongoDB.")
except Exception as exc:
    client = None
    user_inputs_collection = None
    blockchain_collection = None
    print(f"MongoDB unavailable; using in-memory operation. Details: {exc}")
