import psycopg2
from psycopg2.extras import RealDictCursor
# Database configuration
DATABASE_CONFIG = {
    "dbname": "rag_chatbot",
    "user": "postgres",
    "password": "root123",
    # "host": "postgres-chatbot",  # docker service name
    "host": "localhost", 
    "port": 5432
}
def get_db_connection():
    conn = psycopg2.connect(
        **DATABASE_CONFIG,
        cursor_factory=RealDictCursor
    )
    try:
        yield conn
    finally:
        conn.close()