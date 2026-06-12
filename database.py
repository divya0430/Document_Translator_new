from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Replace with your actual MongoDB URI from your .env file
MONGO_URI = os.getenv("MONGO_URI")
client = AsyncIOMotorClient(MONGO_URI)
db = client["DocTrans_DB"]
collection = db["analysis_logs"]

async def save_to_mongo(user_name, domain, filename, score, summary):
    """Saves a new analysis record to the database."""
    try:
        log_entry = {
            "user_name": user_name,
            "domain": domain,
            "filename": filename,
            "score": score,
            "summary": summary,
            "timestamp": datetime.utcnow()
        }
        await collection.insert_one(log_entry)
        print(f"✔️ Saved to MongoDB: {filename}")
    except Exception as e:
        print(f"❌ MongoDB Save Error: {e}")

async def get_all_logs():
    """Retrieves the last 10 scans for the History Table."""
    try:
        cursor = collection.find().sort("timestamp", -1).limit(10)
        logs = await cursor.to_list(length=10)
        
        # Format the data so JavaScript can read it easily
        for log in logs:
            log["_id"] = str(log["_id"]) # Convert MongoDB ID to string
            if isinstance(log["timestamp"], datetime):
                log["timestamp"] = log["timestamp"].strftime("%Y-%m-%d %H:%M")
        return logs
    except Exception as e:
        print(f"❌ MongoDB Fetch Error: {e}")
        return []