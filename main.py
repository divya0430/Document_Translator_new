from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
# import motor.motor_asyncio
# from bson import ObjectId
import datetime
import uvicorn
from engine import process_document 

app = FastAPI()

# 1. ALLOW CORS (Essential for local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. MONGODB CONNECTION
# Note: Using 127.0.0.1 is often more stable than 'localhost' on some systems
# client = motor.motor_asyncio.AsyncIOMotorClient("mongodb://127.0.0.1:27017")
# db = client.doctrans_db
# collection = db.analysis_history

# 3. ANALYSIS ROUTE
@app.post("/analyze")
async def analyze_route(file: UploadFile = File(...), domain: str = Form(...)):
    try:
        # Read file bytes
        file_bytes = await file.read()
        
        # Process through engine.py
        # 1. Update this line to catch all 5 returned values
        risk_score, ghosts, summary, risk_status, suggestion = process_document(file_bytes, domain, file.filename)
        
        # 2. Add 'status' and 'suggestion' to the log_entry dictionary
        log_entry = {
            "filename": file.filename,
            "domain": domain,
            "score": risk_score,
            "ghosts": ghosts,
            "summary": summary,
            "status": risk_status,      # <--- Add this
            "suggestion": suggestion,   # <--- Add this
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Prepare log entry
        log_entry = {
            "filename": file.filename,
            "domain": domain,
            "score": risk_score,
            "ghosts": ghosts,  # Ensure this matches your engine.py output
            "summary": summary,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Save to MongoDB
        # result = await collection.insert_one(log_entry)
        
        # # Add the string version of ID for the Frontend
        # log_entry["_id"] = str(result.inserted_id)
        
        # RETURN DATA: This dictionary is what your script.js 'data' variable becomes
        return log_entry
        
    except Exception as e:
        print(f"Backend Error: {e}") # Log error to terminal for debugging
        raise HTTPException(status_code=500, detail=str(e))

# # 4. HISTORY ROUTE (Sorted by most recent)
# @app.get("/history")
# async def get_history():
#     logs = []
#     # Fetch all records, sorted by latest timestamp
#     cursor = collection.find().sort("timestamp", -1)
#     async for doc in cursor:
#         doc["_id"] = str(doc["_id"]) 
#         logs.append(doc)
#     return logs

# # 5. DELETE ROUTE
# @app.delete("/delete/{item_id}")
# async def delete_record(item_id: str):
#     try:
#         # Convert string ID back to MongoDB ObjectId
#         result = await collection.delete_one({"_id": ObjectId(item_id)})
        
#         if result.deleted_count == 1:
#             return {"status": "success", "message": "Record deleted successfully"}
#         else:
#             raise HTTPException(status_code=404, detail="Record not found")
#     except Exception as e:
#         raise HTTPException(status_code=400, detail="Invalid ID format or Database error")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)