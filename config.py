"""
ClearQuote NL-SQL System Configuration
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Groq LLM Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_KEY_FALLBACK = os.getenv("GROQ_API_KEY_FALLBACK")
GROQ_MODEL = "llama-3.3-70b-versatile"  # Best model for SQL generation

# Database Configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "clearquote"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "")
}

# Query Safety Settings
MAX_QUERY_RESULTS = 1000  # Limit results to prevent memory issues
QUERY_TIMEOUT = 30  # Seconds

# Synonym Mappings for informal queries
PANEL_SYNONYMS = {
    "front": "front_bumper",
    "front side": "front_bumper",
    "front bumper": "front_bumper",
    "back": "rear_bumper",
    "back side": "rear_bumper",
    "back bumper": "rear_bumper",
    "rear": "rear_bumper",
    "rear bumper": "rear_bumper",
    "left door": "door_left",
    "right door": "door_right",
    "left": "door_left",
    "right": "door_right",
    "hood": "bonnet",
    "bonnet": "bonnet"
}

SEVERITY_SYNONYMS = {
    "major": "severe",
    "serious": "severe",
    "heavy": "severe",
    "bad": "severe",
    "medium": "moderate",
    "normal": "moderate",
    "small": "minor",
    "light": "minor",
    "little": "minor"
}

DAMAGE_SYNONYMS = {
    "dented": "dent",
    "scratched": "scratch",
    "cracked": "crack",
    "broken": "crack"
}
