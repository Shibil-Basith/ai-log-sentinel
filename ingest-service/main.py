from fastapi import FastAPI, HTTPException
import redis
import os
import json

app = FastAPI(title="Log Ingestion Service")

# Connect to Redis using the hostname defined in docker-compose
REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
r = redis.Redis(host=REDIS_HOST, port=6379, db=0)

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/ingest")
async def ingest_log(log_data: dict):
    try:
        # Check if message exists in the incoming JSON
        if "message" not in log_data:
            raise HTTPException(status_code=400, detail="Missing 'message' field")
        
        # Push log into the Redis queue
        r.rpush("log_queue", json.dumps(log_data))
        return {"status": "queued", "payload": log_data}
    except redis.ConnectionError:
        raise HTTPException(status_code=500, detail="Redis connection failed")
