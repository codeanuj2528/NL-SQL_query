"""
ClearQuote NL-SQL Chat Application
Streamlit-based chat interface for natural language database queries
"""
import streamlit as st
import time
from datetime import datetime

st.set_page_config(
    page_title="ClearQuote NL-SQL Assistant",
    page_icon="car",
    layout="wide",
    initial_sidebar_state="expanded"
)

from engine import create_engine, create_executor, create_answer_generator
from utils import create_cache, create_logger
from database import test_connection, create_database_if_not_exists, run_schema, init_connection_pool


st.markdown("""
<style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 1rem 1rem 0.25rem 1rem;
        margin: 0.5rem 0;
        max-width: 80%;
        margin-left: auto;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        color: #333;
        padding: 1rem 1.5rem;
        border-radius: 1rem 1rem 1rem 0.25rem;
        margin: 0.5rem 0;
        max-width: 80%;
    }
    
    .sql-block {
        background: #1e1e1e;
        color: #9cdcfe;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: 'Consolas', 'Monaco', monospace;
        font-size: 0.85rem;
        overflow-x: auto;
        margin: 0.5rem 0;
    }
    
    .stat-card {
        background: white;
        border-radius: 0.75rem;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .stat-value {
        font-size: 1.5rem;
        font-weight: bold;
        color: #667eea;
    }
    
    .stat-label {
        font-size: 0.85rem;
        color: #666;
    }
    
    .stButton>button {
        border-radius: 0.5rem;
        border: 1px solid #667eea;
        background: white;
        color: #667eea;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        background: #667eea;
        color: white;
    }
    
    .css-1d391kg {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    .main-header {
        text-align: center;
        padding: 1rem 0 2rem 0;
    }
    
    .main-header h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    
    .confidence-high { color: #28a745; }
    .confidence-medium { color: #ffc107; }
    .confidence-low { color: #dc3545; }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize all session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "engine" not in st.session_state:
        st.session_state.engine = create_engine()
    
    if "executor" not in st.session_state:
        st.session_state.executor = create_executor()
    
    if "answer_gen" not in st.session_state:
        st.session_state.answer_gen = create_answer_generator()
    
    if "cache" not in st.session_state:
        st.session_state.cache = create_cache()
    
    if "logger" not in st.session_state:
        st.session_state.logger = create_logger()
    
    if "db_initialized" not in st.session_state:
        st.session_state.db_initialized = False


EXAMPLE_QUERIES = [
    "What is the average repair cost for rear bumper damages in last 30 days?",
    "How many vehicles had severe damages on the front panel this month?",
    "Which car models have the highest repair cost variance?",
    "Show me all Toyota vehicles with their total repair costs",
    "What are the most common damage types?",
    "List approved repairs with cost greater than 30000",
    "How many damages were detected per panel?",
    "What is the total quote amount for all vehicles?",
]


def render_header():
    """Render the main header"""
    st.markdown("""
    <div class="main-header">
        <h1>ClearQuote NL-SQL Assistant</h1>
        <p style="color: #666; font-size: 1.1rem;">
            Ask questions about vehicle damages, repairs, and costs in natural language
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with examples and stats"""
    with st.sidebar:
        st.markdown("## Example Queries")
        st.markdown("Click any example to try it:")
        
        for query in EXAMPLE_QUERIES:
            if st.button(query, key=f"example_{hash(query)}", use_container_width=True):
                return query
        
        st.markdown("---")
        
        st.markdown("## Database Status")
        success, msg = test_connection()
        if success:
            st.success("Connected")
        else:
            st.error("Not Connected")
            if st.button("Retry Connection"):
                st.rerun()
        
        st.markdown("---")
        
        st.markdown("## Query Analytics")
        try:
            stats = st.session_state.logger.get_analytics()
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Queries", stats["total_queries"])
            with col2:
                st.metric("Success Rate", f"{stats['success_rate']:.1f}%")
            
            col3, col4 = st.columns(2)
            with col3:
                st.metric("Avg Response", f"{stats['avg_response_time_ms']:.0f}ms")
            with col4:
                st.metric("Avg Confidence", f"{stats['avg_confidence']:.0%}")
        except Exception as e:
            st.info("No query history yet")
        
        st.markdown("---")
        
        st.markdown("## Actions")
        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.session_state.engine.clear_history()
            st.rerun()
        
        if st.button("Clear Cache", use_container_width=True):
            st.session_state.cache.clear()
            st.success("Cache cleared!")
    
    return None


def render_chat_messages():
    """Render all chat messages"""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and "sql" in message:
                with st.expander("View Generated SQL"):
                    st.code(message["sql"], language="sql")
                    if "confidence" in message:
                        conf = message["confidence"]
                        conf_class = "high" if conf >= 0.8 else "medium" if conf >= 0.5 else "low"
                        st.markdown(f"**Confidence:** <span class='confidence-{conf_class}'>{conf:.0%}</span>", 
                                  unsafe_allow_html=True)


def process_query(user_query: str):
    """Process a user query and generate response"""
    start_time = time.time()
    
    st.session_state.messages.append({"role": "user", "content": user_query})
    
    with st.chat_message("user"):
        st.markdown(user_query)
    
    with st.chat_message("assistant"):
        with st.spinner("Analyzing your question..."):
            cached = st.session_state.cache.get(user_query)
            
            if cached:
                sql = cached["sql"]
                result = cached["result"]
                st.info("Retrieved from cache")
            else:
                nl_result = st.session_state.engine.generate_sql(user_query)
                
                if nl_result.get("needs_clarification"):
                    response = f"{nl_result.get('clarification_question', 'Could you please clarify your question?')}"
                    st.markdown(response)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response
                    })
                    return
                
                sql = nl_result.get("sql")
                confidence = nl_result.get("confidence", 0)
                explanation = nl_result.get("explanation", "")
                
                if not sql or not nl_result.get("is_safe", True):
                    response = "I couldn't generate a safe SQL query for your question. Please try rephrasing."
                    st.markdown(response)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response
                    })
                    return
                
                result = st.session_state.executor.execute(sql)
                
                if result["success"]:
                    st.session_state.cache.set(user_query, sql, result)
        
        if result["success"]:
            with st.spinner("Generating answer..."):
                answer = st.session_state.answer_gen.generate_answer(
                    user_query=user_query,
                    sql=sql,
                    results=result["data"],
                    columns=result["columns"],
                    sql_explanation=nl_result.get("explanation", "") if not cached else ""
                )
            
            st.markdown(answer)
            
            if result["row_count"] > 1:
                with st.expander(f"View Raw Data ({result['row_count']} rows)"):
                    import pandas as pd
                    df = pd.DataFrame(result["data"])
                    st.dataframe(df, use_container_width=True)
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sql": sql,
                "confidence": nl_result.get("confidence", 0) if not cached else 1.0
            })
            
            elapsed_ms = int((time.time() - start_time) * 1000)
            st.session_state.logger.log_query(
                user_query=user_query,
                generated_sql=sql,
                sql_confidence=nl_result.get("confidence") if not cached else 1.0,
                execution_success=True,
                row_count=result["row_count"],
                response_time_ms=elapsed_ms
            )
        else:
            error_msg = result["error"]
            
            fixed_sql = st.session_state.executor.get_self_healing_suggestions(error_msg, sql)
            
            if fixed_sql and fixed_sql != sql:
                st.info("Attempting to fix the query...")
                retry_result = st.session_state.executor.execute(fixed_sql)
                
                if retry_result["success"]:
                    answer = st.session_state.answer_gen.generate_answer(
                        user_query=user_query,
                        sql=fixed_sql,
                        results=retry_result["data"],
                        columns=retry_result["columns"]
                    )
                    st.markdown(answer)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sql": fixed_sql,
                        "confidence": 0.7
                    })
                    return
            
            error_response = f"""Query Execution Error

I generated the following SQL but it failed to execute:

```sql
{sql}
```

Error: {error_msg}

Please try rephrasing your question or be more specific about what you're looking for.
"""
            st.markdown(error_response)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_response,
                "sql": sql
            })
            
            elapsed_ms = int((time.time() - start_time) * 1000)
            st.session_state.logger.log_query(
                user_query=user_query,
                generated_sql=sql,
                execution_success=False,
                execution_error=error_msg,
                response_time_ms=elapsed_ms
            )


def check_database_setup():
    """Check and setup database if needed"""
    if not st.session_state.db_initialized:
        with st.spinner("Checking database connection..."):
            success, msg = test_connection()
            
            if not success:
                st.warning("Database not connected. Attempting setup...")
                
                if create_database_if_not_exists():
                    if run_schema():
                        st.success("Database setup complete!")
                        st.session_state.db_initialized = True
                    else:
                        st.error("Failed to create database schema")
                        st.stop()
                else:
                    st.error("Failed to create database. Please check PostgreSQL is running.")
                    st.info("""
                    Troubleshooting:
                    1. Open pgAdmin from Start menu
                    2. Check if PostgreSQL service is running
                    3. Verify password in .env file is correct
                    """)
                    st.stop()
            else:
                st.session_state.db_initialized = True


def main():
    """Main application entry point"""
    init_session_state()
    render_header()
    check_database_setup()
    
    example_query = render_sidebar()
    render_chat_messages()
    
    if example_query:
        process_query(example_query)
    
    if prompt := st.chat_input("Ask a question about vehicle damages, repairs, or costs..."):
        process_query(prompt)


if __name__ == "__main__":
    main()
