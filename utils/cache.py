"""
Query Cache
Caches query results to improve performance for repeated queries
"""
import sqlite3
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any


class QueryCache:
    """
    SQLite-based query result cache
    """
    
    def __init__(self, cache_file: str = "cache.db", ttl_hours: int = 24):
        self.cache_file = cache_file
        self.ttl = timedelta(hours=ttl_hours)
        self._init_db()
    
    def _init_db(self):
        """Initialize the cache database"""
        with sqlite3.connect(self.cache_file) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS query_cache (
                    query_hash TEXT PRIMARY KEY,
                    user_query TEXT,
                    sql TEXT,
                    result TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    hit_count INTEGER DEFAULT 0
                )
            """)
            conn.commit()
    
    def _hash_query(self, query: str) -> str:
        """Create a hash of the query for lookup"""
        normalized = ' '.join(query.lower().split())
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def get(self, user_query: str) -> Optional[Dict[str, Any]]:
        """
        Get cached result for a query
        
        Args:
            user_query: The user's natural language query
            
        Returns:
            Dict with sql and result, or None if not cached
        """
        query_hash = self._hash_query(user_query)
        
        with sqlite3.connect(self.cache_file) as conn:
            cursor = conn.execute(
                "SELECT sql, result, created_at FROM query_cache WHERE query_hash = ?",
                (query_hash,)
            )
            row = cursor.fetchone()
            
            if row:
                sql, result_json, created_at = row
                created = datetime.fromisoformat(created_at)
                
                if datetime.now() - created < self.ttl:
                    conn.execute(
                        "UPDATE query_cache SET hit_count = hit_count + 1 WHERE query_hash = ?",
                        (query_hash,)
                    )
                    conn.commit()
                    
                    return {
                        "sql": sql,
                        "result": json.loads(result_json)
                    }
                else:
                    conn.execute("DELETE FROM query_cache WHERE query_hash = ?", (query_hash,))
                    conn.commit()
        
        return None
    
    def set(self, user_query: str, sql: str, result: Dict[str, Any]):
        """
        Cache a query result
        
        Args:
            user_query: The user's natural language query
            sql: The generated SQL
            result: The query result
        """
        query_hash = self._hash_query(user_query)
        result_json = json.dumps(result)
        
        with sqlite3.connect(self.cache_file) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO query_cache (query_hash, user_query, sql, result, created_at, hit_count)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (query_hash, user_query, sql, result_json, datetime.now().isoformat()))
            conn.commit()
    
    def clear(self):
        """Clear all cached entries"""
        with sqlite3.connect(self.cache_file) as conn:
            conn.execute("DELETE FROM query_cache")
            conn.commit()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with sqlite3.connect(self.cache_file) as conn:
            cursor = conn.execute("SELECT COUNT(*), SUM(hit_count) FROM query_cache")
            row = cursor.fetchone()
            return {
                "total_entries": row[0] or 0,
                "total_hits": row[1] or 0
            }


def create_cache() -> QueryCache:
    """Factory function to create cache"""
    return QueryCache()
