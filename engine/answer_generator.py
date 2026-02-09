"""
Answer Generator
Converts SQL results into human-readable, user-friendly responses
"""
import sys
import os
from typing import Dict, Any, List
from groq import Groq

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import GROQ_API_KEY, GROQ_MODEL


class AnswerGenerator:
    """
    Converts SQL query results into natural language answers
    """
    
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
    
    def generate_answer(
        self, 
        user_query: str, 
        sql: str, 
        results: List[Dict], 
        columns: List[str],
        sql_explanation: str = ""
    ) -> str:
        """
        Generate a human-readable answer from SQL results
        
        Args:
            user_query: Original user question
            sql: The SQL query that was executed
            results: List of result dictionaries
            columns: List of column names
            sql_explanation: Optional explanation of what the SQL does
            
        Returns:
            Human-readable answer string
        """
        if not results:
            return self._generate_empty_response(user_query)
        
        if len(results) == 1 and len(columns) == 1:
            return self._format_single_value(user_query, columns[0], results[0][columns[0]])
        
        return self._generate_llm_response(user_query, sql, results, columns, sql_explanation)
    
    def _generate_empty_response(self, user_query: str) -> str:
        """Generate response for empty results"""
        return f"""No results found

I searched the database for your query: "{user_query}"

This could mean:
- No data matches your criteria
- The time period specified has no records
- The filters are too restrictive

Try:
- Expanding the time range
- Removing some filters
- Checking for typos in names
"""
    
    def _format_single_value(self, user_query: str, column: str, value: Any) -> str:
        """Format a single value result"""
        if value is None:
            return "No data available for this query."
        
        if 'cost' in column.lower() or 'amount' in column.lower():
            formatted_value = f"Rs. {value:,.2f}" if isinstance(value, (int, float)) else str(value)
        elif 'count' in column.lower():
            formatted_value = f"{int(value):,}" if isinstance(value, (int, float)) else str(value)
        elif 'percentage' in column.lower() or 'rate' in column.lower():
            formatted_value = f"{value:.1f}%" if isinstance(value, (int, float)) else str(value)
        elif 'average' in column.lower() or 'avg' in column.lower():
            formatted_value = f"Rs. {value:,.2f}" if isinstance(value, (int, float)) else str(value)
        else:
            formatted_value = str(value)
        
        display_column = column.replace('_', ' ').title()
        
        return f"""{display_column}

{formatted_value}

Based on your query: "{user_query}"
"""
    
    def _generate_llm_response(
        self, 
        user_query: str, 
        sql: str, 
        results: List[Dict], 
        columns: List[str],
        sql_explanation: str
    ) -> str:
        """Use LLM to generate natural language response for complex results"""
        
        display_results = results[:20]
        
        prompt = f"""Convert these SQL query results into a clear, helpful answer for the user.

User's Question: {user_query}

SQL Query: {sql}

Query Explanation: {sql_explanation}

Results ({len(results)} rows total, showing first {len(display_results)}):
{display_results}

Columns: {columns}

Instructions:
1. Answer the user's question directly in the first line
2. Provide key insights from the data
3. Format numbers nicely (use Rs. for currency, commas for large numbers)
4. If showing a list, use bullet points
5. Keep it concise but informative
6. If there are trends or patterns, mention them

Respond with ONLY the answer, no preamble."""

        try:
            response = self.client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that converts database query results into clear, user-friendly answers. Always format currency as Rs. and use proper number formatting."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return self._generate_fallback_response(user_query, results, columns)
    
    def _generate_fallback_response(
        self, 
        user_query: str, 
        results: List[Dict], 
        columns: List[str]
    ) -> str:
        """Generate a simple table-based response as fallback"""
        response = f"Results for: {user_query}\n\n"
        response += f"Found {len(results)} records.\n\n"
        
        for i, row in enumerate(results[:10], 1):
            response += f"{i}. "
            parts = []
            for col in columns:
                value = row.get(col, 'N/A')
                if isinstance(value, float):
                    if 'cost' in col.lower():
                        value = f"Rs. {value:,.2f}"
                    else:
                        value = f"{value:.2f}"
                parts.append(f"{col}: {value}")
            response += " | ".join(parts) + "\n"
        
        if len(results) > 10:
            response += f"\n...and {len(results) - 10} more records"
        
        return response


def create_answer_generator() -> AnswerGenerator:
    """Factory function to create answer generator"""
    return AnswerGenerator()
