"""
SQL Query Executor
Safely executes validated SQL queries and returns results
"""
import sys
import os
from typing import Dict, Any, List, Tuple, Optional
from datetime import date, datetime
from decimal import Decimal

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connector import execute_query
from config import MAX_QUERY_RESULTS


class SQLExecutor:
    """
    Safe SQL Query Executor with result formatting
    """
    
    def __init__(self):
        self.last_error = None
    
    def execute(self, sql: str) -> Dict[str, Any]:
        """
        Execute a SQL query safely
        
        Args:
            sql: The SQL query to execute
            
        Returns:
            Dict with keys: success, data, columns, row_count, error
        """
        if not sql:
            return {
                "success": False,
                "data": [],
                "columns": [],
                "row_count": 0,
                "error": "No SQL query provided"
            }
        
        sql_upper = sql.upper()
        if 'LIMIT' not in sql_upper:
            sql = f"{sql} LIMIT {MAX_QUERY_RESULTS}"
        
        try:
            success, result, columns = execute_query(sql)
            
            if success:
                formatted_data = self._format_results(result, columns)
                return {
                    "success": True,
                    "data": formatted_data,
                    "columns": columns,
                    "row_count": len(result),
                    "error": None
                }
            else:
                self.last_error = result
                return {
                    "success": False,
                    "data": [],
                    "columns": [],
                    "row_count": 0,
                    "error": result
                }
                
        except Exception as e:
            self.last_error = str(e)
            return {
                "success": False,
                "data": [],
                "columns": [],
                "row_count": 0,
                "error": str(e)
            }
    
    def _format_results(self, results: List[tuple], columns: List[str]) -> List[Dict]:
        """Convert raw database results to list of dictionaries"""
        formatted = []
        
        for row in results:
            row_dict = {}
            for i, col in enumerate(columns):
                value = row[i]
                
                if isinstance(value, (date, datetime)):
                    value = value.isoformat()
                elif isinstance(value, Decimal):
                    value = float(value)
                
                row_dict[col] = value
            
            formatted.append(row_dict)
        
        return formatted
    
    def get_self_healing_suggestions(self, error: str, original_sql: str) -> Optional[str]:
        """
        Attempt to fix common SQL errors
        
        Args:
            error: The error message from PostgreSQL
            original_sql: The original SQL that failed
            
        Returns:
            Corrected SQL or None if can't fix
        """
        error_lower = error.lower()
        
        fixes = {
            'column "front_panel" does not exist': 
                lambda sql: sql.replace("front_panel", "front_bumper"),
            'column "back_bumper" does not exist': 
                lambda sql: sql.replace("back_bumper", "rear_bumper"),
            'column "left_door" does not exist': 
                lambda sql: sql.replace("left_door", "door_left"),
            'column "right_door" does not exist': 
                lambda sql: sql.replace("right_door", "door_right"),
            'column "hood" does not exist': 
                lambda sql: sql.replace("hood", "bonnet"),
            'syntax error at or near "group"':
                lambda sql: sql,
        }
        
        for error_pattern, fix_func in fixes.items():
            if error_pattern in error_lower:
                return fix_func(original_sql)
        
        return None


def create_executor() -> SQLExecutor:
    """Factory function to create SQL executor"""
    return SQLExecutor()
