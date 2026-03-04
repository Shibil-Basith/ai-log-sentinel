from fastapi import FastAPI, HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import time

app = FastAPI(title="Log Analysis API")

# Database connection details from environment variables
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://admin:password123@db:5432/logs_db')

def get_db_connection():
    """Establishes a connection to the PostgreSQL database."""
    while True:
        try:
            conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
            return conn
        except Exception as e:
            print(f"Connecting to database failed: {e}. Retrying...")
            time.sleep(2)

@app.get("/health")
def health_check():
    return {"status": "api is running"}

@app.get("/logs")
def get_logs(severity: str = None):
    """Fetches logs from the database, optionally filtered by severity."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if severity:
        query = "SELECT * FROM analyzed_logs WHERE severity = %s ORDER BY timestamp DESC"
        cur.execute(query, (severity.upper(),))
    else:
        query = "SELECT * FROM analyzed_logs ORDER BY timestamp DESC"
        cur.execute(query)
    
    logs = cur.fetchall()
    cur.close()
    conn.close()
    return logs

@app.get("/stats")
def get_stats():
    """Provides a count of logs grouped by their severity level."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT severity, COUNT(*) as count FROM analyzed_logs GROUP BY severity")
    stats = cur.fetchall()
    cur.close()
    conn.close()
    return stats
