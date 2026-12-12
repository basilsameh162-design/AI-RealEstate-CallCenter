
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from project root
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=api_key) if api_key else None


def get_ai_client():
    """Return the configured OpenAI client."""
    if client is None:
        raise RuntimeError("OPENAI_API_KEY is missing from .env")

    return client




