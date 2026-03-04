import redis
import time
import os
import json
import psycopg2
from psycopg2 import sql

# Environment variables with defaults
REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://admin:password123@db:5432/logs_db')

def connect_db():
    """Retry logic for database connection."""
    while True:
        try:
            conn = psycopg2.connect(DATABASE_URL)
            return conn
        except Exception as e:
            print(f"Waiting for database... {e}")
            time.sleep(2)

def main():
    # Connect to services
    conn = connect_db()
    cur = conn.cursor()
    r = redis.Redis(host=REDIS_HOST, port=6379, db=0)

    # Create table if it doesn't exist
    cur.execute("""
        CREATE TABLE IF NOT EXISTS analyzed_logs (
            id SERIAL PRIMARY KEY,
            content TEXT,
            severity TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    print("Worker started. Listening for logs...")

    while True:
        try:
            # Wait for a log from the 'log_queue'
            _, log_json = r.blpop("log_queue")
            log = json.loads(log_json)
            message = log.get("message", "No message")

            # Simulated AI Analysis Logic
            # In a real app, you'd call an LLM or ML model here
            message_upper = message.upper()
            if "ERROR" in message_upper or "CRITICAL" in message_upper:
                severity = "CRITICAL"
            elif "WARN" in message_upper:
                severity = "WARNING"
            else:
                severity = "INFO"

            # Save to PostgreSQL
            cur.execute(
                "INSERT INTO analyzed_logs (content, severity) VALUES (%s, %s)",
                (message, severity)
            )
            conn.commit()
            print(f"Processed: [{severity}] {message}")

        except Exception as e:
            print(f"Error processing log: {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
