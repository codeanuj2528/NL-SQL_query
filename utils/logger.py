"""
Query Logger
Logs all queries for analytics and debugging
"""
import sqlite3
from datetime import datetime
from typing import Optional, Dict, Any, List


class QueryLogger:
    """
    SQLite-based query logging for analytics
    """
    
    def __init__(self, log_file: str = "audit.db"):
        self.log_file = log_file
        self._init_db()
    
    def _init_db(self):
        """Initialize the logging database"""
        with sqlite3.connect(self.log_file) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS query_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_query TEXT,
                    generated_sql TEXT,
                    sql_confidence REAL,
                    execution_success BOOLEAN,
                    execution_error TEXT,
                    row_count INTEGER,
                    response_time_ms INTEGER
                )
            """)
            conn.commit()
    
    def log_query(
        self,
        user_query: str,
        generated_sql: Optional[str] = None,
        sql_confidence: Optional[float] = None,
        execution_success: bool = False,
        execution_error: Optional[str] = None,
        row_count: int = 0,
        response_time_ms: int = 0
    ):
        """
        Log a query execution
        """
        with sqlite3.connect(self.log_file) as conn:
            conn.execute("""
                INSERT INTO query_logs 
                (user_query, generated_sql, sql_confidence, execution_success, 
                 execution_error, row_count, response_time_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                user_query,
                generated_sql,
                sql_confidence,
                execution_success,
                execution_error,
                row_count,
                response_time_ms
            ))
            conn.commit()
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent queries"""
        with sqlite3.connect(self.log_file) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM query_logs ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get query analytics"""
        with sqlite3.connect(self.log_file) as conn:
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total_queries,
                    SUM(CASE WHEN execution_success THEN 1 ELSE 0 END) as successful_queries,
                    AVG(response_time_ms) as avg_response_time_ms,
                    AVG(sql_confidence) as avg_confidence
                FROM query_logs
            """)
            row = cursor.fetchone()
            
            total = row[0] or 0
            successful = row[1] or 0
            
            return {
                "total_queries": total,
                "successful_queries": successful,
                "success_rate": (successful / total * 100) if total > 0 else 0,
                "avg_response_time_ms": row[2] or 0,
                "avg_confidence": row[3] or 0
            }
    
    def get_error_summary(self) -> List[Dict[str, Any]]:
        """Get summary of errors"""
        with sqlite3.connect(self.log_file) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT execution_error, COUNT(*) as count
                FROM query_logs
                WHERE execution_success = 0 AND execution_error IS NOT NULL
                GROUP BY execution_error
                ORDER BY count DESC
                LIMIT 10
            """)
            return [dict(row) for row in cursor.fetchall()]


def create_logger() -> QueryLogger:
    """Factory function to create logger"""
    return QueryLogger()
