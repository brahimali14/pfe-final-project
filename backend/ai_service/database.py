import os
import time
import psycopg2
from psycopg2.pool import ThreadedConnectionPool
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost:5432/agriculture_db")

try:
    db_pool = ThreadedConnectionPool(1, 20, DATABASE_URL)
    print("PostgreSQL connection pool initialized.")
except Exception as e:
    raise RuntimeError(f"Cannot connect to database: {e}")


@contextmanager
def get_db_connection():
    conn = None
    last_err = None
    for _ in range(3):
        try:
            conn = db_pool.getconn()
            break
        except Exception as e:
            last_err = e
            time.sleep(1)
    if conn is None:
        raise RuntimeError(f"Database connection failed after retries: {last_err}")
    try:
        yield conn
    finally:
        try:
            if not conn.closed:
                conn.rollback()
        except Exception:
            pass
        db_pool.putconn(conn)