import os
from pathlib import Path

from crewai import LLM
from dotenv import load_dotenv

# Locate the backend directory
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from backend/.env
load_dotenv(BACKEND_DIR / ".env")


# Read configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "openai/gpt-6.2-sol")


# Validate configuration
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing from the .env file")


# Create reusable LLM instance
llm = LLM(
    model=OPENAI_MODEL,
    api_key=OPENAI_API_KEY,
    timeout=60,
    max_retries=2,
)
