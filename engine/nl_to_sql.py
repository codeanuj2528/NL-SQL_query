"""
NL to SQL Conversion Engine
Core module for converting natural language to SQL queries using Groq LLM
"""
import json
import re
import sys
import os
from typing import Optional, Dict, Any, Tuple
from groq import Groq

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import GROQ_API_KEY, GROQ_API_KEY_FALLBACK, GROQ_MODEL, PANEL_SYNONYMS, SEVERITY_SYNONYMS, DAMAGE_SYNONYMS
from prompts.system_prompt import build_prompt_with_examples


class NLToSQLEngine:
    """
    Natural Language to SQL Conversion Engine
    Uses Groq LLM with schema-aware prompts
    """
    
    def __init__(self):
        # Try primary key first, fallback to secondary if it fails
        try:
            self.client = Groq(api_key=GROQ_API_KEY)
            self.current_key = "primary"
        except Exception as e:
            print(f"Primary API key failed, using fallback: {str(e)}")
            self.client = Groq(api_key=GROQ_API_KEY_FALLBACK)
            self.current_key = "fallback"
        
        self.base_messages = build_prompt_with_examples()
        self.conversation_history = []
    
    def preprocess_query(self, user_query: str) -> str:
        """
        Preprocess user query to replace informal terms with database values
        """
        processed = user_query.lower()
        
        # Replace panel synonyms
        for informal, formal in PANEL_SYNONYMS.items():
            pattern = r'\b' + re.escape(informal) + r'\b'
            processed = re.sub(pattern, formal, processed)
        
        # Replace severity synonyms
        for informal, formal in SEVERITY_SYNONYMS.items():
            pattern = r'\b' + re.escape(informal) + r'\b'
            processed = re.sub(pattern, formal, processed)
        
        # Replace damage synonyms
        for informal, formal in DAMAGE_SYNONYMS.items():
            pattern = r'\b' + re.escape(informal) + r'\b'
            processed = re.sub(pattern, formal, processed)
        
        return processed
    
    def generate_sql(self, user_query: str) -> Dict[str, Any]:
        """
        Generate SQL from natural language query
        
        Args:
            user_query: The user's natural language question
            
        Returns:
            Dict with keys: sql, explanation, confidence, needs_clarification, clarification_question
        """
        processed_query = self.preprocess_query(user_query)
        
        messages = self.base_messages.copy()
        messages.extend(self.conversation_history[-4:])
        
        messages.append({
            "role": "user",
            "content": f"Original query: {user_query}\nProcessed query: {processed_query}"
        })
        
        # Retry logic for API failures
        max_retries = 3
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=messages,
                    temperature=0.1,
                    max_tokens=1000,
                    response_format={"type": "json_object"}
                )
                
                result_text = response.choices[0].message.content
                result = json.loads(result_text)
                
                if result.get("sql"):
                    result["sql"] = self.clean_sql(result["sql"])
                    result["is_safe"] = self.validate_sql_safety(result["sql"])
                else:
                    result["is_safe"] = True
                
                self.conversation_history.append({"role": "user", "content": user_query})
                self.conversation_history.append({"role": "assistant", "content": result_text})
                
                return result
                
            except json.JSONDecodeError as e:
                print(f"JSON parse error (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    return {
                        "sql": None,
                        "explanation": f"Failed to parse LLM response: {str(e)}",
                        "confidence": 0.0,
                        "needs_clarification": True,
                        "clarification_question": "Could you please rephrase your question?",
                        "is_safe": True
                    }
            except Exception as e:
                error_msg = str(e)
                print(f"API error (attempt {attempt + 1}/{max_retries}): {error_msg}")
                
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    return {
                        "sql": None,
                        "explanation": f"Error generating SQL: {error_msg}",
                        "confidence": 0.0,
                        "needs_clarification": True,
                        "clarification_question": "An error occurred. Please try again.",
                        "is_safe": True
                    }
    
    def clean_sql(self, sql: str) -> str:
        """Clean and format the SQL query"""
        sql = re.sub(r'```sql\s*', '', sql)
        sql = re.sub(r'```\s*', '', sql)
        sql = ' '.join(sql.split())
        sql = sql.rstrip(';')
        return sql
    
    def validate_sql_safety(self, sql: str) -> bool:
        """
        Validate that SQL is safe to execute (no modifications)
        
        Returns:
            bool: True if safe, False if dangerous
        """
        sql_upper = sql.upper()
        
        dangerous_keywords = [
            'INSERT INTO', 'UPDATE ', 'DELETE FROM', 'DROP ', 'ALTER ',
            'TRUNCATE ', 'CREATE ', 'GRANT ', 'REVOKE ', 'EXEC ', 'EXECUTE '
        ]
        
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                return False
        
        injection_patterns = [';--', '/*', '*/']
        for pattern in injection_patterns:
            if pattern in sql:
                return False
        
        sql_stripped = sql_upper.strip()
        if not (sql_stripped.startswith('SELECT') or sql_stripped.startswith('WITH')):
            return False
        
        return True
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []


def create_engine() -> NLToSQLEngine:
    """Factory function to create NLToSQL engine"""
    return NLToSQLEngine()


if __name__ == "__main__":
    engine = create_engine()
    
    test_queries = [
        "What is the average repair cost for rear bumper damages?",
        "How many severe damages were detected this month?",
        "Which models have the most repairs?",
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = engine.generate_sql(query)
        print(f"SQL: {result.get('sql', 'No SQL generated')}")
        print(f"Explanation: {result.get('explanation')}")
        print(f"Confidence: {result.get('confidence')}")
