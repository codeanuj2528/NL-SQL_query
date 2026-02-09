"""
Database Connection Handler for ClearQuote
Manages PostgreSQL connections with pooling and error handling
"""
import psycopg2
from psycopg2 import pool, sql
from contextlib import contextmanager
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG, QUERY_TIMEOUT

connection_pool = None

def init_connection_pool(min_conn=1, max_conn=10):
    """Initialize the connection pool"""
    global connection_pool
    try:
        connection_pool = psycopg2.pool.ThreadedConnectionPool(
            min_conn, max_conn,
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            database=DB_CONFIG["database"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        return True
    except psycopg2.Error as e:
        print(f"Error creating connection pool: {e}")
        return False

@contextmanager
def get_connection():
    """Get a connection from the pool with automatic cleanup"""
    global connection_pool
    
    if connection_pool is None:
        init_connection_pool()
    
    conn = None
    try:
        conn = connection_pool.getconn()
        yield conn
    finally:
        if conn:
            connection_pool.putconn(conn)

def execute_query(query: str, params: tuple = None, fetch: bool = True):
    """
    Execute a SQL query safely with timeout and error handling
    
    Args:
        query: SQL query string
        params: Query parameters (for parameterized queries)
        fetch: Whether to fetch results
        
    Returns:
        tuple: (success: bool, result/error: list/str, columns: list)
    """
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = '{QUERY_TIMEOUT * 1000}'")
                cur.execute(query, params)
                
                if fetch:
                    columns = [desc[0] for desc in cur.description] if cur.description else []
                    results = cur.fetchall()
                    return True, results, columns
                else:
                    conn.commit()
                    return True, cur.rowcount, []
                    
        except psycopg2.Error as e:
            conn.rollback()
            return False, str(e), []

def test_connection():
    """Test database connection"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                return True, "Connection successful!"
    except Exception as e:
        return False, str(e)

def create_database_if_not_exists():
    """Create the clearquote database if it doesn't exist"""
    try:
        conn = psycopg2.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            database="postgres",
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        conn.autocommit = True
        
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = 'clearquote'")
            if not cur.fetchone():
                cur.execute("CREATE DATABASE clearquote")
                print("[OK] Database 'clearquote' created successfully!")
            else:
                print("[OK] Database 'clearquote' already exists!")
        
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

def run_schema():
    """Run the schema SQL file to create tables"""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    
    with open(schema_path, 'r') as f:
        schema_sql = f.read()
    
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
                conn.commit()
                print("[OK] Schema created successfully!")
                return True
        except Exception as e:
            conn.rollback()
            print(f"[ERROR] Error creating schema: {e}")
            return False

if __name__ == "__main__":
    print("Testing database connection...")
    create_database_if_not_exists()
    success, message = test_connection()
    print(f"{'[OK]' if success else '[FAIL]'} {message}")
